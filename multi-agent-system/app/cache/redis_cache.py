
import hashlib
import json
import os
from typing import Optional

import redis.asyncio as redis

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")
CACHE_TTL_SECONDS = int(os.environ.get("CACHE_TTL_SECONDS", "3600"))

_client: Optional[redis.Redis] = None


def get_client() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.from_url(REDIS_URL, decode_responses=True)
    return _client


def _cache_key(session_id: str, query: str) -> str:
    raw = f"{session_id}:{query}".encode("utf-8")
    return "chat_cache:" + hashlib.sha256(raw).hexdigest()


async def get_cached_response(session_id: str, query: str) -> Optional[dict]:
    client = get_client()
    key = _cache_key(session_id, query)
    value = await client.get(key)
    if value is None:
        return None
    return json.loads(value)


async def set_cached_response(session_id: str, query: str, response: dict) -> None:
    client = get_client()
    key = _cache_key(session_id, query)
    await client.set(key, json.dumps(response), ex=CACHE_TTL_SECONDS)
