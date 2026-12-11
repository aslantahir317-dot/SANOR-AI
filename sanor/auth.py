"""Hashed API-key storage and admin authentication helpers."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
KEYS_PATH = Path(os.getenv("SANOR_KEYS_FILE", ROOT / "data" / "api_keys.json"))
router = APIRouter(prefix="/v1/keys", tags=["api-keys"])


def _read() -> list[dict]:
    KEYS_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not KEYS_PATH.exists():
        return []
    try:
        value = json.loads(KEYS_PATH.read_text(encoding="utf-8"))
        return value if isinstance(value, list) else []
    except (OSError, json.JSONDecodeError):
        raise HTTPException(status_code=500, detail="API anahtar deposu okunamadı.")


def _write(items: list[dict]) -> None:
    KEYS_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp = KEYS_PATH.with_suffix(".tmp")
    temp.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temp, KEYS_PATH)


def require_admin(authorization: str | None = Header(default=None)) -> None:
    expected = os.getenv("SANOR_ADMIN_TOKEN", "")
    supplied = authorization.removeprefix("Bearer ").strip() if authorization else ""
    if not expected or not hmac.compare_digest(supplied, expected):
        raise HTTPException(status_code=403, detail="Yönetici erişimi reddedildi. SANOR_ADMIN_TOKEN ayarlanmalı.")


def verify_api_key(raw_key: str) -> bool:
    digest = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()
    return any(hmac.compare_digest(item.get("hash", ""), digest) and not item.get("revoked", False) for item in _read())


class KeyRequest(BaseModel):
    label: str = Field(default="SANOR client", min_length=1, max_length=50)


@router.post("", dependencies=[])
def create_key(item: KeyRequest, authorization: str | None = Header(default=None)):
    require_admin(authorization)
    raw = "sanor_" + secrets.token_urlsafe(32)
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    entries = _read()
    entries.append({"id": secrets.token_hex(8), "label": item.label, "hash": digest, "revoked": False})
    _write(entries)
    return {"api_key": raw, "warning": "Bu anahtar yalnızca şimdi gösterilir. Güvenli yerde sakla."}


@router.get("")
def list_keys(authorization: str | None = Header(default=None)):
    require_admin(authorization)
    return {"items": [{k: v for k, v in row.items() if k != "hash"} for row in _read()]}


@router.delete("/{key_id}")
def revoke_key(key_id: str, authorization: str | None = Header(default=None)):
    require_admin(authorization)
    entries = _read()
    found = False
    for row in entries:
        if row.get("id") == key_id:
            row["revoked"] = True
            found = True
    if not found:
        raise HTTPException(status_code=404, detail="Anahtar bulunamadı.")
    _write(entries)
    return {"revoked": True, "id": key_id}
