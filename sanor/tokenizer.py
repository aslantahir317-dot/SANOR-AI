"""SANOR's self-contained UTF-8 byte tokenizer.

This intentionally uses a fixed 256-token vocabulary so training needs no
pretrained tokenizer files. It preserves every valid UTF-8 byte sequence.
"""
from __future__ import annotations


class SanorTokenizer:
    vocab_size = 256
    name = "sanor-utf8-byte-v1"

    def encode(self, text: str) -> list[int]:
        if not isinstance(text, str):
            raise TypeError("Tokenizer input must be text")
        return list(text.encode("utf-8"))

    def decode(self, token_ids: list[int] | tuple[int, ...]) -> str:
        values = list(token_ids)
        if any(not isinstance(token, int) or token < 0 or token > 255 for token in values):
            raise ValueError("Token IDs must be integers from 0 to 255")
        return bytes(values).decode("utf-8", errors="replace")
