"""NeMo Guardrails wrapper: runs input and output rails only."""
import os

from langchain_community.chat_models import ChatOpenAI
from nemoguardrails import LLMRails, RailsConfig

_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config")

# A chat client, so NeMo calls the chat completions endpoint
_llm = ChatOpenAI(
    model="primary-llm",
    openai_api_base=os.environ["LITELLM_BASE_URL"],
    openai_api_key=os.environ["LITELLM_MASTER_KEY"],
    max_tokens=1024,
)

_rails = LLMRails(RailsConfig.from_path(_CONFIG_PATH), llm=_llm)


async def apply_input_rails(message: str) -> tuple[bool, str]:
    """Returns (allowed, message_or_refusal)."""
    result = await _rails.generate_async(
        messages=[{"role": "user", "content": message}],
        options={"rails": ["input"]},
    )
    content = result.response[0]["content"]
    # A message that passes comes back unchanged
    return content == message, content


async def apply_output_rails(bot_message: str, user_message: str = "") -> str:
    """Returns the answer, or the rail's refusal if it is blocked."""
    result = await _rails.generate_async(
        messages=[
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": bot_message},
        ],
        options={"rails": ["output"]},
    )
    return result.response[0]["content"]