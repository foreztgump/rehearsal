"""Content-safe transcript event summaries for local logs."""
from __future__ import annotations

import hashlib

DIGEST_CHARS = 12


def text_debug_values(text: str) -> tuple[int, str]:
    return len(text), hashlib.sha256(text.encode("utf-8")).hexdigest()[:DIGEST_CHARS]


def transcript_debug_values(event) -> tuple[bool, int, str]:
    chars, digest = text_debug_values(getattr(event, "transcript", "") or "")
    return bool(getattr(event, "is_final", False)), chars, digest
