import os
from pathlib import Path

import torch
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from sanor.model import SanorGPT, generate
from sanor.app_builder import router as app_builder_router
from sanor.control import router as control_router
from sanor.memory import router as memory_router, get_memory_context
from sanor.auth import router as keys_router, verify_api_key
from sanor.admin import router as admin_router
from sanor.studio import router as studio_router
from sanor.coder import router as coder_router
from sanor.brain import router as brain_router

ROOT = Path(__file__).resolve().parent
MODEL_PATH = Path(os.getenv("SANOR_WEIGHTS", ROOT / "checkpoints" / "sanor.pt"))
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
app = FastAPI(title="SANOR AI", description="Sıfırdan eğitilen SANOR dil modeli API'si", version="0.3.0")
for router in (app_builder_router, control_router, memory_router, keys_router, admin_router, studio_router, coder_router, brain_router):
    app.include_router(router)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False,
                   allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])
model = None


@app.middleware("http")
async def optional_api_key_guard(request: Request, call_next):
    protected = ("/v1/chat", "/v1/app-builder", "/v1/memory", "/v1/studio", "/v1/control", "/v1/coder")
    path = request.url.path
    if os.getenv("SANOR_REQUIRE_API_KEY", "0") == "1" and any(
        path == prefix or path.startswith(prefix + "/") for prefix in protected
    ):
        authorization = request.headers.get("authorization", "")
        raw_key = authorization.removeprefix("Bearer ").strip()
        if not raw_key or not verify_api_key(raw_key):
            from fastapi.responses import JSONResponse
            return JSONResponse(status_code=401, content={"detail": "Geçerli SANOR API anahtarı gerekli."})
    return await call_next(request)


class ChatRequest(BaseModel):
    model: str = "sanor"
    messages: list[dict] = Field(min_length=1, max_length=32)
    max_tokens: int = Field(default=120, ge=1, le=512)
    temperature: float = Field(default=0.8, ge=0.1, le=2.0)
    use_memory: bool = True


def load_model():
    global model
    if model is not None:
        return model
    if not MODEL_PATH.exists():
        raise HTTPException(status_code=503, detail="SANOR henüz eğitilmedi. Önce train.py çalıştırıp checkpoints/sanor.pt oluştur.")
    checkpoint = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=True)
    config = checkpoint["config"]
    model = SanorGPT(**config).to(DEVICE)
    model.load_state_dict(checkpoint["model"])
    model.eval()
    return model


@app.get("/")
def root():
    return {"name": "SANOR AI", "version": "0.3.0", "engine": "SANOR-GPT-from-scratch"}


@app.get("/health")
def health():
    return {"status": "ok", "engine": "SANOR-GPT-from-scratch",
            "trained_model_available": MODEL_PATH.exists(), "device": DEVICE}


@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": "sanor", "object": "model", "owned_by": "sanor"}]}


@app.post("/v1/chat/completions")
def chat(req: ChatRequest):
    net = load_model()
    parts = []
    if req.use_memory:
        saved_notes = get_memory_context()
        if saved_notes:
            parts.append("system: Kullanıcının SANOR hafızasına kendi isteğiyle kaydettiği notlar. Bunları yalnızca alakalıysa dikkate al:\n" + saved_notes)
    for item in req.messages[-8:]:
        role = str(item.get("role", "user")).strip().lower()
        if role not in {"system", "user", "assistant"}:
            continue
        content = str(item.get("content", ""))[:8000]
        parts.append(f"{role}: {content}")
    prompt = "\n".join(parts) + "\nassistant: "
    answer = generate(net, prompt, max_new_tokens=req.max_tokens,
                      temperature=req.temperature, device=DEVICE)
    return {"id": "sanor-local-1", "object": "chat.completion", "model": "sanor",
            "choices": [{"index": 0, "message": {"role": "assistant", "content": answer},
                         "finish_reason": "stop"}]}
