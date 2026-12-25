import json

from agents.llm_client import call_llm

SYSTEM_PROMPT = (
    "You are an action-planning agent. Given the user's request, break it "
    "into a short ordered list of concrete steps. Respond ONLY with JSON in "
    'the form {"steps": ["step 1", "step 2", ...]} and nothing else.'
)


async def run(query: str, history: list[dict]) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": query})

    raw = await call_llm(messages)
    try:
        parsed = json.loads(raw)
        steps = parsed.get("steps", [])
        return "Plan:\n" + "\n".join(f"{i+1}. {s}" for i, s in enumerate(steps))
    except json.JSONDecodeError:
        return raw
