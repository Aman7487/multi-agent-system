"""Simple API-key auth dependency for FastAPI routes."""
import os
from fastapi import Header, HTTPException, status

VALID_API_KEYS = set(
    k.strip() for k in os.environ.get("API_KEYS", "dev-local-key").split(",") if k.strip()
)


async def verify_api_key(x_api_key: str = Header(default=None)) -> str:
    """FastAPI dependency: raises 401 if the API key is missing/invalid."""
    if not x_api_key or x_api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid API key (expected header: X-API-Key)",
        )
    return x_api_key
