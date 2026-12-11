"""Small administrative status endpoint; never exposes secrets."""
from __future__ import annotations
import os
from pathlib import Path
import torch
from fastapi import APIRouter, Header
from sanor.auth import require_admin

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = Path(os.getenv("SANOR_WEIGHTS", ROOT / "checkpoints" / "sanor.pt"))
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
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
