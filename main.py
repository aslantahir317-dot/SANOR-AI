import os
from typing import Any

import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

APP_NAME = "SANOR AI"
MODEL_URL = os.getenv("SANOR_MODEL_URL", "http://127.0.0.1:8081").rstrip("/")
MODEL_NAME = os.getenv("SANOR_MODEL_NAME", "sanor")
UPSTREAM_MODEL = os.getenv("SANOR_UPSTREAM_MODEL", "qwen")
API_KEY = os.getenv("SANOR_API_KEY", "")
TIMEOUT = float(os.getenv("SANOR_TIMEOUT", "120"))

app = FastAPI(
    title=APP_NAME,
    description="SANOR AI - OpenAI uyumlu yapay zekâ API'si",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


class ChatRequest(BaseModel):
    model: str = MODEL_NAME
    messages: list[dict[str, Any]] = Field(min_length=1)
    temperature: float | None = Field(default=0.7, ge=0, le=2)
    max_tokens: int | None = Field(default=512, ge=1, le=4096)
    stream: bool = False


def verify_api_key(authorization: str | None) -> None:
    if not API_KEY:
        raise HTTPException(
            status_code=503,
            detail="SANOR_API_KEY ayarlanmamış. Önce ortam değişkenini tanımla.",
        )
    expected = f"Bearer {API_KEY}"
    if authorization != expected:
        raise HTTPException(status_code=401, detail="Geçersiz veya eksik API anahtarı.")


@app.get("/")
async def root():
    return {"name": APP_NAME, "version": "0.1.0", "docs": "/docs"}


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "SANOR AI",
        "model": MODEL_NAME,
        "api_key_configured": bool(API_KEY),
    }


@app.get("/v1/models")
async def list_models(authorization: str | None = Header(default=None)):
    verify_api_key(authorization)
    return {
        "object": "list",
        "data": [{"id": MODEL_NAME, "object": "model", "owned_by": "sanor"}],
    }


@app.post("/v1/chat/completions")
async def chat_completions(
    request: ChatRequest,
    authorization: str | None = Header(default=None),
):
    verify_api_key(authorization)

    if request.stream:
        raise HTTPException(
            status_code=400,
            detail="İlk sürümde stream=false kullan. Akış desteği sonraki sürüme eklenecek.",
        )

    payload = request.model_dump()
    payload["model"] = UPSTREAM_MODEL

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            response = await client.post(
                f"{MODEL_URL}/v1/chat/completions",
                json=payload,
            )
            response.raise_for_status()
            return response.json()
    except httpx.ConnectError:
        raise HTTPException(
            status_code=502,
            detail="SANOR model motoruna bağlanılamadı. Qwen/llama.cpp sunucusunu kontrol et.",
        )
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Model yanıtı zaman aşımına uğradı.")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Model motoru hata döndürdü: HTTP {exc.response.status_code}",
        )
    except ValueError:
        raise HTTPException(status_code=502, detail="Model motorundan geçersiz JSON yanıtı geldi.")
