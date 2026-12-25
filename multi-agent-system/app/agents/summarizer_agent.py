from agents.llm_client import call_llm

SYSTEM_PROMPT = (
    "You are a summarization agent. Produce a concise, well-structured "
    "summary of the content the user provides. Prefer bullet points for "
    "multi-part content, and keep the summary shorter than the original."
)


async def run(query: str, history: list[dict]) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": query})
    return await call_llm(messages)
