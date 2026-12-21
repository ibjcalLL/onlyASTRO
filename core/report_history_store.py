"""Bounded, atomic local storage for recent JyotiSangam report history."""
import json
import os
import tempfile
from datetime import datetime

MAX_HISTORY_RECORDS = 20
MAX_REPORT_TEXT_CHARS = 500_000
_ENCRYPTED_PREFIX = b"JSGH1\\n"


def _is_android():
    try:
        from kivy.utils import platform
        return platform == "android"
    except Exception:
        return False


def _encode_payload(payload):
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if _is_android():
        from core.android_keystore import encrypt
        return encrypt(raw)
    return raw


def _decode_payload(raw):
    if raw.startswith(_ENCRYPTED_PREFIX):
        from core.android_keystore import decrypt
        raw = decrypt(raw)
    elif _is_android():
        # Migrate older app-private JSON history on first read. If encryption
        # cannot be established, do not continue writing plaintext on Android.
        payload = json.loads(raw.decode("utf-8"))
        records = normalize_history(payload.get("records")) if isinstance(payload, dict) else []
        save_history(_MIGRATION_PATH[0], records)
        return {"version": 1, "records": records}
    return json.loads(raw.decode("utf-8"))


_MIGRATION_PATH = [None]


def _record(value):
    if not isinstance(value, dict):
        return None
    name, date, text = value.get("name", ""), value.get("date", ""), value.get("text", "")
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
    if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
        raise ValueError("A non-empty history path is required.")
    try:
        with open(path, "rb") as stream:
            raw = stream.read()
    except (OSError, ValueError, TypeError):
        return []
    if _is_android() and not raw.startswith(_ENCRYPTED_PREFIX):
        try:
            payload = json.loads(raw.decode("utf-8"))
            if not isinstance(payload, dict) or payload.get("version") != 1:
                return []
            records = normalize_history(payload.get("records"))
            save_history(path, records)
            return records
        except Exception:
            return []
    try:
        payload = _decode_payload(raw)
    except Exception:
        return []
    if not isinstance(payload, dict) or payload.get("version") != 1:
        return []
    return normalize_history(payload.get("records"))


def save_history(path, records):
    if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
        raise ValueError("A non-empty history path is required.")
    target = os.path.abspath(os.fspath(path))
    parent = os.path.dirname(target)
    os.makedirs(parent, exist_ok=True)
    payload = {"version": 1, "updated_at": datetime.utcnow().isoformat() + "Z",
               "records": normalize_history(records)}
    encoded = _encode_payload(payload)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("wb", dir=parent, prefix=".history-",
                                         suffix=".tmp", delete=False) as stream:
            temporary = stream.name
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
        temporary = None
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)
    return target


def clear_history(path):
    """Cryptographically revoke Android history then remove its ciphertext."""
    if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
        raise ValueError("A non-empty history path is required.")
    target = os.path.abspath(os.fspath(path))
    if _is_android():
        from core.android_keystore import delete_key
        delete_key()
    try:
        os.unlink(target)
    except FileNotFoundError:
        pass
    return target
