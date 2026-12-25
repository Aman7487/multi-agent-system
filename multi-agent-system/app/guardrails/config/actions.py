"""Custom actions referenced by the output rails (check_facts, check_toxicity).

These are intentionally simple so the project runs without extra paid
services. Swap in a real NLI/fact-checking model or a hosted moderation
endpoint for a stronger production version.
"""
from nemoguardrails.actions import action


@action(name="check_facts")
async def check_facts(context: dict | None = None, **kwargs) -> bool:
    """Returns True if the response appears grounded. Placeholder heuristic:
    flags very short, assertion-only answers with no hedging or detail as
    lower-confidence. Replace with a real groundedness/NLI check against
    retrieved context for a stronger guarantee."""
    response = (context or {}).get("bot_message", "") if context else ""
    return len(response.strip()) > 20


@action(name="check_toxicity")
async def check_toxicity(context: dict | None = None, **kwargs) -> bool:
    """Returns True if the response looks toxic. Placeholder keyword check —
    swap for a real moderation model/API (e.g. a hosted moderation
    endpoint or a local classifier) in production."""
    banned_terms = ["kill yourself", "hate speech placeholder"]
    response = (context or {}).get("bot_message", "").lower() if context else ""
    return any(term in response for term in banned_terms)
