
import os

from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

LITELLM_BASE_URL = os.environ.get("LITELLM_BASE_URL", "http://litellm:4000")
LITELLM_MASTER_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-local-dev-master-key")
DEFAULT_MODEL = os.environ.get("DEFAULT_MODEL", "primary-llm")

client = AsyncOpenAI(base_url=LITELLM_BASE_URL, api_key=LITELLM_MASTER_KEY)


@retry(wait=wait_exponential(multiplier=1, min=1, max=10), stop=stop_after_attempt(3))
async def call_llm(
    messages: list[dict], model: str = DEFAULT_MODEL, temperature: float = 0.2
) -> str:
   
    response = await client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content or ""
