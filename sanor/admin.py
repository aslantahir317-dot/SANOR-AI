"""Small administrative status endpoint; never exposes secrets."""
from __future__ import annotations
from fastapi import APIRouter, Header
from sanor.auth import require_admin
from main import MODEL_PATH, DEVICE

router = APIRouter(prefix="/v1/admin", tags=["admin"])


@router.get("/status")
def admin_status(authorization: str | None = Header(default=None)):
    require_admin(authorization)
    return {
        "service": "SANOR AI",
        "model_file_available": MODEL_PATH.exists(),
        "device": DEVICE,
        "admin_token_configured": True,
        "secret_values_exposed": False,
    }
