"""Bounded, atomic local storage for recent JyotiSangam report history.

The store contains report text and display metadata only. Callers decide the
storage location and must keep it inside the app-private data directory.
"""
import json
import os
import tempfile
from datetime import datetime

MAX_HISTORY_RECORDS = 20
MAX_REPORT_TEXT_CHARS = 500_000


def _record(value):
    if not isinstance(value, dict):
        return None
    name = value.get("name", "")
    date = value.get("date", "")
    text = value.get("text", "")
    if not all(isinstance(item, str) for item in (name, date, text)):
        return None
    if len(text) > MAX_REPORT_TEXT_CHARS:
        return None
    metadata = value.get("metadata", {})
    if not isinstance(metadata, dict):
        metadata = {}
    safe_metadata = {}
    import math
    for key, item in metadata.items():
        if not isinstance(key, str) or not isinstance(item, (str, int, float, bool)):
            continue
        if isinstance(item, float) and not math.isfinite(item):
            continue
        safe_metadata[key[:80]] = str(item)[:200]
    record = {"name": name[:120], "date": date[:40], "text": text}
    if safe_metadata:
        record["metadata"] = safe_metadata
    return record


def normalize_history(records):
    """Return newest-first valid records, bounded to the supported history size."""
    if not isinstance(records, (list, tuple)):
        return []
    result = []
    for item in records:
        clean = _record(item)
        if clean is not None:
            result.append(clean)
        if len(result) >= MAX_HISTORY_RECORDS:
            break
    return result


def load_history(path):
    """Load valid history; missing or malformed files safely yield empty history."""
    if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
        raise ValueError("A non-empty history path is required.")
    try:
        with open(path, "r", encoding="utf-8") as stream:
            payload = json.load(stream)
    except (OSError, ValueError, TypeError):
        return []
    if not isinstance(payload, dict) or payload.get("version") != 1:
        return []
    return normalize_history(payload.get("records"))


def save_history(path, records):
    """Atomically replace the history file without leaving partial JSON behind."""
    if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
        raise ValueError("A non-empty history path is required.")
    target = os.path.abspath(os.fspath(path))
    parent = os.path.dirname(target)
    os.makedirs(parent, exist_ok=True)
    payload = {"version": 1, "updated_at": datetime.utcnow().isoformat() + "Z",
               "records": normalize_history(records)}
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=parent, prefix=".history-", suffix=".tmp",
            delete=False,
        ) as stream:
            temporary = stream.name
            json.dump(payload, stream, ensure_ascii=False, separators=(",", ":"))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
        temporary = None
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)
    return target


def clear_history(path):
    """Persist an empty history using the same atomic replacement contract."""
    return save_history(path, [])
