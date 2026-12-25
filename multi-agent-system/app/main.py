from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from auth.middleware import verify_api_key
from cache.redis_cache import get_cached_response, set_cached_response
from guardrails.rails import apply_input_rails, apply_output_rails
from memory.conversation import get_history, init_models, save_message
from agents.router import run_multi_agent
from task_queue.tasks import run_research_task

from dotenv import load_dotenv

load_dotenv(override=True)

import os

print("Tracing:", os.getenv("LANGSMITH_TRACING"))
print("API key loaded:", bool(os.getenv("LANGSMITH_API_KEY")))

from agents import planner


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_models()
    yield


app = FastAPI(title="Multi-Agent AI System", lifespan=lifespan)


class ChatRequest(BaseModel):
    query: str
    session_id: str
    async_mode: bool = False  # push to Celery instead of answering inline


class ChatResponse(BaseModel):
    answer: str
    agent: str
    cached: bool = False
    task_id: str | None = None


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, api_key: str = Depends(verify_api_key)):
    # 1. Cache check
    cached = await get_cached_response(payload.session_id, payload.query)
    if cached:
        return ChatResponse(**cached, cached=True)

    # 2. Input guardrails
    allowed, rail_message = await apply_input_rails(payload.query)
    if not allowed:
        return ChatResponse(answer=rail_message, agent="guardrails", cached=False)

    history = await get_history(payload.session_id)

    # 3. Async path: push to Celery and return a task id immediately
    if payload.async_mode:
        task = run_research_task.delay(payload.query, history)
        return ChatResponse(answer="", agent="queued", task_id=task.id)

    # 4. Run the multi-agent graph inline
    result = await run_multi_agent(payload.query, history)

    # 5. Output guardrails
    safe_answer = await apply_output_rails(result["answer"])

    # 6. Persist + cache
    await save_message(payload.session_id, "user", payload.query)
    await save_message(payload.session_id, "assistant", safe_answer, agent=result["agent"])

    response = {"answer": safe_answer, "agent": result["agent"]}
    await set_cached_response(payload.session_id, payload.query, response)

    return ChatResponse(**response, cached=False)


@app.get("/status/{task_id}")
async def status(task_id: str, api_key: str = Depends(verify_api_key)):
    result = run_research_task.AsyncResult(task_id)
    if result.state == "PENDING":
        return {"state": result.state}
    if result.state == "FAILURE":
        raise HTTPException(status_code=500, detail=str(result.result))
    return {"state": result.state, "result": result.result}


@app.get("/history/{session_id}")
async def history(session_id: str, api_key: str = Depends(verify_api_key)):
    return await get_history(session_id, limit=100)
