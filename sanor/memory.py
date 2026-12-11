"""Local, user-controlled SQLite memory for SANOR."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv("SANOR_MEMORY_DB", ROOT / "data" / "memory.sqlite3"))
router = APIRouter(prefix="/v1/memory", tags=["memory"])


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    return db


def get_memory_context(limit: int = 12, max_chars: int = 4000) -> str:
    """Return only user-saved notes, newest first, bounded for the model context."""
    with connect() as db:
        rows = db.execute(
            "SELECT content FROM memories ORDER BY id DESC LIMIT ?", (max(1, min(limit, 30)),)
        ).fetchall()
    selected = []
    used = 0
    for row in rows:
        content = str(row["content"]).strip().replace("\x00", "")
        if not content:
            continue
        remaining = max_chars - used
        if remaining <= 0:
            break
        content = content[:remaining]
        selected.append(content)
        used += len(content) + 1
    return "\n".join(selected)


class MemoryInput(BaseModel):
    content: str = Field(min_length=1, max_length=2000)


@router.get("")
def list_memories(limit: int = 50):
    if not 1 <= limit <= 100:
        raise HTTPException(status_code=422, detail="limit 1 ile 100 arasında olmalı.")
    with connect() as db:
        rows = db.execute("SELECT id, content, created_at FROM memories ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return {"items": [dict(row) for row in rows], "count": len(rows)}


@router.post("")
def add_memory(item: MemoryInput):
    content = item.content.strip()
    if not content:
        raise HTTPException(status_code=422, detail="Boş hafıza kaydedilemez.")
    with connect() as db:
        cursor = db.execute("INSERT INTO memories(content) VALUES (?)", (content,))
        memory_id = cursor.lastrowid
    return {"id": memory_id, "saved": True}


@router.delete("/{memory_id}")
def delete_memory(memory_id: int):
    with connect() as db:
        cursor = db.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Hafıza bulunamadı.")
    return {"deleted": True, "id": memory_id}


@router.delete("")
def clear_memories():
    with connect() as db:
        db.execute("DELETE FROM memories")
    return {"deleted_all": True}
