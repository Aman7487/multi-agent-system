import json
from typing import TypedDict

from langgraph.graph import END, StateGraph

from agents import action_agent, research_agent, summarizer_agent
from agents.llm_client import call_llm

CLASSIFY_PROMPT = (
    "Classify the user's message into exactly one category: "
    '"research", "summarize", or "action". '
    'Respond ONLY with JSON: {"category": "..."}'
)


class AgentState(TypedDict):
    query: str
    history: list[dict]
    category: str
    answer: str


async def classify_node(state: AgentState) -> AgentState:
    messages = [
        {"role": "system", "content": CLASSIFY_PROMPT},
        {"role": "user", "content": state["query"]},
    ]
    raw = await call_llm(messages, temperature=0.0)
    try:
        category = json.loads(raw).get("category", "research")
    except json.JSONDecodeError:
        category = "research"
    if category not in ("research", "summarize", "action"):
        category = "research"
    return {**state, "category": category}


async def research_node(state: AgentState) -> AgentState:
    answer = await research_agent.run(state["query"], state["history"])
    return {**state, "answer": answer}


async def summarize_node(state: AgentState) -> AgentState:
    answer = await summarizer_agent.run(state["query"], state["history"])
    return {**state, "answer": answer}


async def action_node(state: AgentState) -> AgentState:
    answer = await action_agent.run(state["query"], state["history"])
    return {**state, "answer": answer}


def _route(state: AgentState) -> str:
    return state["category"]


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("classify", classify_node)
    graph.add_node("research", research_node)
    graph.add_node("summarize", summarize_node)
    graph.add_node("action", action_node)

    graph.set_entry_point("classify")
    graph.add_conditional_edges(
        "classify",
        _route,
        {"research": "research", "summarize": "summarize", "action": "action"},
    )
    graph.add_edge("research", END)
    graph.add_edge("summarize", END)
    graph.add_edge("action", END)
    return graph.compile()


_compiled_graph = build_graph()


async def run_multi_agent(query: str, history: list[dict]) -> dict:
    """Entry point used by the API layer. Returns {"answer", "agent"}."""
    result = await _compiled_graph.ainvoke(
        {"query": query, "history": history, "category": "", "answer": ""}
    )
    return {"answer": result["answer"], "agent": result["category"]}
