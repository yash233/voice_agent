#!/usr/bin/env python3
"""
Lightweight API server to issue LiveKit access tokens for the frontend.
"""

import os
import random
import string
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from livekit import api
from dotenv import load_dotenv


LIVEKIT_URL = os.getenv("LIVEKIT_URL")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")


class TokenRequest(BaseModel):
    participant_name: str
    room_name: Optional[str] = None


load_dotenv()

app = FastAPI(title="Telecom Voice Agent Token API")

# CORS (safe even with dev proxy; useful if hitting directly from FE)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"]
    ,
    allow_headers=["*"],
)


def _require_env(var_name: str) -> str:
    value = os.getenv(var_name)
    if not value:
        raise HTTPException(status_code=500, detail=f"Missing environment variable: {var_name}")
    return value


async def generate_room_name(prefix: str = "support") -> str:
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return f"{prefix}-{suffix}"


@app.post("/token")
async def generate_token(request: TokenRequest):
    """Generate LiveKit access token for voice calls"""
    try:
        # Ensure required env vars are present
        lk_url = _require_env("LIVEKIT_URL")
        lk_key = _require_env("LIVEKIT_API_KEY")
        lk_secret = _require_env("LIVEKIT_API_SECRET")

        room_name = request.room_name or await generate_room_name()

        token = api.AccessToken(lk_key, lk_secret)
        token.with_identity(request.participant_name) \
            .with_name(request.participant_name) \
            .with_grants(api.VideoGrants(
                room_join=True,
                room=room_name,
                can_publish=True,
                can_subscribe=True,
                can_publish_data=True
            ))

        jwt_token = token.to_jwt()

        return {
            "token": jwt_token,
            "url": lk_url,
            "room": room_name
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate token: {str(e)}")


@app.get("/getToken", response_class=PlainTextResponse)
async def get_token(name: str = Query("Guest"), room: Optional[str] = Query(None)):
    try:
        lk_key = _require_env("LIVEKIT_API_KEY")
        lk_secret = _require_env("LIVEKIT_API_SECRET")

        room_name = room or (await generate_room_name())

        token = api.AccessToken(lk_key, lk_secret) \
            .with_identity(name) \
            .with_name(name) \
            .with_grants(api.VideoGrants(
                room_join=True,
                room=room_name
            ))

        return token.to_jwt()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate token: {str(e)}")


@app.get("/")
async def root():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api_server:app", host="0.0.0.0", port=7001, reload=True)


