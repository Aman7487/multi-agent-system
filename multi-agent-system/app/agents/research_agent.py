from agents.llm_client import call_llm

SYSTEM_PROMPT = (
    "You are a research agent. Answer the user's question thoroughly and "
    "factually, citing reasoning steps where useful. If you are not certain "
    "of a fact, say so explicitly rather than guessing."
)


async def run(query: str, history: list[dict]) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": query})
    return await call_llm(messages)
