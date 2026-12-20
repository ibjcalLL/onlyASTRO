"""Integrity manifest helpers for exported JyotiSangam reports."""
import hashlib
import json
import os
import tempfile


def build_export_manifest(path, metadata=None, language="en"):
    """Describe an existing export with a content digest and safe metadata."""
    if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
        raise ValueError("A non-empty export path is required.")
    if not isinstance(language, str) or not language.strip():
        raise ValueError("A report language code is required.")
    target = os.fspath(path)
    if not os.path.isfile(target):
        raise ValueError("Export artifact does not exist.")
    digest = hashlib.sha256()
    size = 0
    with open(target, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    safe_metadata = {}
    if metadata is not None:
        if not isinstance(metadata, dict):
            raise TypeError("Export metadata must be a mapping.")
        for key, value in metadata.items():
            if isinstance(key, str) and isinstance(value, (str, int, float, bool)):
                safe_metadata[key[:80]] = str(value)[:500]
    return {
        "schema_version": 1,
        "file_name": os.path.basename(target),
        "size_bytes": size,
        "sha256": digest.hexdigest(),
        "language": language.strip().lower()[:12],
        "metadata": safe_metadata,
    }


def write_export_manifest(path, manifest):
    """Atomically write a validated JSON manifest next to the chosen target."""
    if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
        raise ValueError("A non-empty manifest path is required.")
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise ValueError("Unsupported export manifest.")
    target = os.path.abspath(os.fspath(path))
    parent = os.path.dirname(target)
    os.makedirs(parent, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=parent, prefix=".export-manifest-",
            suffix=".tmp", delete=False,
        ) as stream:
            temporary = stream.name
            json.dump(manifest, stream, ensure_ascii=False, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
        temporary = None
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)
    return target
