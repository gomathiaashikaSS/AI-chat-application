import hashlib
import os

from fastapi import Header, HTTPException


API_KEY = os.getenv("API_KEY", "task2-secret-key")


def get_api_key(
    x_api_key: str = Header(...)
):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )

    return hashlib.sha256(
        x_api_key.encode()
    ).hexdigest()