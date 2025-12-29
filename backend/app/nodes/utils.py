from __future__ import annotations

import hashlib
import json
from typing import Any


def stable_hash(data: Any) -> str:
    """Stable sha256 hash for nested dict/list structures."""
    try:
        payload = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    except TypeError:
        # fallback: string repr
        payload = repr(data)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
