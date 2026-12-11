"""SANOR BRAIN status and training-readiness diagnostics."""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import APIRouter

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = Path(os.getenv("SANOR_TRAIN_DATA", ROOT / "data" / "train.txt"))
MODEL_PATH = Path(os.getenv("SANOR_WEIGHTS", ROOT / "checkpoints" / "sanor.pt"))
router = APIRouter(prefix="/v1/brain", tags=["brain"])


def brain_status() -> dict[str, object]:
    dataset_bytes = DATA_PATH.stat().st_size if DATA_PATH.is_file() else 0
    dataset_text = DATA_PATH.read_text(encoding="utf-8") if DATA_PATH.is_file() else ""
    checkpoint_bytes = MODEL_PATH.stat().st_size if MODEL_PATH.is_file() else 0
    dialogue_examples = dataset_text.count("user:")
    return {
        "name": "SANOR BRAIN",
        "architecture": "SANOR-GPT decoder-only Transformer",
        "initialization": "random-from-scratch",
        "tokenizer": "UTF-8 byte-level (256 tokens)",
        "dataset": {
            "path": str(DATA_PATH),
            "bytes": dataset_bytes,
            "characters": len(dataset_text),
            "dialogue_examples": dialogue_examples,
        },
        "checkpoint": {
            "available": MODEL_PATH.is_file(),
            "bytes": checkpoint_bytes,
            "path": str(MODEL_PATH),
        },
        "training_readiness": "ready_for_experiment" if dataset_bytes >= 10000 else "needs_more_data",
        "limitations": [
            "A small byte-level prototype is not a production-quality language model.",
            "The repository training corpus must be expanded and evaluated before useful chat quality can be expected.",
        ],
    }


@router.get("/status")
def status() -> dict[str, object]:
    return brain_status()
