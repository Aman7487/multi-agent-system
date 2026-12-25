# Multi-Agent AI System (Local / No-Cloud)

A production-style multi-agent application: FastAPI backend, LangGraph-based
agent routing, NeMo Guardrails for input/output safety, LiteLLM Gateway for
multi-provider LLM routing with fallback, Redis caching, Postgres-backed
conversation memory, Celery for async task queueing, and a Streamlit frontend.
Everything runs with Docker Compose — no AWS/GCP/Azure required.

## Architecture

```
Frontend (Streamlit) -> Nginx -> FastAPI
                                   |
                 +-----------------+-----------------+
                 |                 |                 |
               Redis           Postgres         NeMo Guardrails
              (cache)          (memory)         (input/output rails)
                 |                                    |
               Celery                            LiteLLM Gateway
              (worker)                                |
                                        +---------------+---------------+
                                        |               |               |
                                      Groq           OpenAI          Ollama
```

## Request flow

1. User sends a query to `POST /chat`.
2. FastAPI checks Redis cache (hash of query + session).
3. Query passes through **NeMo Guardrails** input rails (jailbreak / PII check).
4. The **router agent** classifies intent and dispatches to a specialist agent
   (research / summarizer / action), built with LangGraph.
5. Specialist agents call the LLM through the **LiteLLM Gateway**, which
   routes to Groq by default and falls back to OpenAI or a local Ollama model.
6. The response passes back through NeMo's output rails (hallucination /
   toxicity check).
7. Response is cached in Redis, stored in Postgres (conversation memory),
   and returned to the user.
8. Longer-running work (e.g. multi-step research) is pushed to a Celery task
   queue so the API responds immediately with a task ID.

## Running it

```bash
cp .env.example .env     # fill in your API keys
docker compose up --build
```

- API: http://localhost:8000/docs
- Frontend: http://localhost:8501
- LiteLLM Gateway: http://localhost:4000

## Project layout

```
app/
  main.py                  FastAPI entrypoint
  agents/                  router + specialist agents (LangGraph)
  guardrails/              NeMo Guardrails config and rails
  memory/                  Postgres-backed conversation memory
  cache/                   Redis caching helpers
  task_queue/              Celery app + tasks
  auth/                    API key middleware
litellm/config.yaml        LiteLLM Gateway routing/fallback config
nginx/nginx.conf           Reverse proxy in front of FastAPI
frontend/app.py            Streamlit chat UI
.github/workflows/ci.yml   Build, test, push image to Docker Hub
```

## Resume-ready bullets this project supports

- Built and deployed an end-to-end multi-agent AI application locally with
  Docker Compose, mirroring production infra patterns.
- Developed a FastAPI backend with API-key auth, guardrails, response
  caching, conversation memory, and request queueing; added retry logic and
  a database connection pool for reliability.
- Routed LLM calls through LiteLLM Gateway for centralized multi-provider
  configuration, retries, and automatic fallback.
- Implemented input/output guardrails with NVIDIA NeMo Guardrails for
  jailbreak detection, PII filtering, and hallucination checks.
- Designed a multi-agent LangGraph workflow (router, research, summarizer,
  action) with structured outputs.
- Automated build, test, and image publishing with GitHub Actions CI/CD.
