"""Accessible plain-text companion export for JyotiSangam reports."""
import os
import tempfile
import re

from core.report_export import plain_report
from core.unicode_text import normalize_unicode


def build_accessible_text(report_text, metadata=None, language="en"):
    """Create a Unicode plain-text document with metadata and readable sections."""
    if not isinstance(report_text, str):
        raise TypeError("Report content must be text.")
    if metadata is not None and not isinstance(metadata, dict):
        raise TypeError("Report metadata must be a mapping.")
    if not isinstance(language, str) or not language.strip():
        raise ValueError("A report language code is required.")
    title = metadata.get("title") if metadata else None
    title = title if isinstance(title, str) and title.strip() else "JyotiSangam Personal Forecast Report"
    clean = normalize_unicode(plain_report(report_text))
    clean = re.sub(r"\n{3,}", "\n\n", clean).strip()
    details = []
    for key, value in sorted((metadata or {}).items()):
        if key == "title" or not isinstance(key, str) or not isinstance(value, (str, int, float, bool)):
            continue
        details.append(f"{key}: {value}")
    lines = [normalize_unicode(title), "=" * min(80, max(8, len(title))), f"Language: {language.strip().lower()}"]
    lines.extend(details)
    lines.extend(["", clean] if clean else ["", "Report content is unavailable."])
    return "\n".join(lines) + "\n"


def write_accessible_text(path, report_text, metadata=None, language="en"):
    """Atomically write the accessible text companion to the requested path."""
    if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
        raise ValueError("A non-empty text export path is required.")
    target = os.path.abspath(os.fspath(path))
    os.makedirs(os.path.dirname(target), exist_ok=True)
    payload = build_accessible_text(report_text, metadata, language)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=os.path.dirname(target),
            prefix=".jyotisangam-text-", suffix=".tmp", delete=False,
        ) as stream:
            temporary = stream.name
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
        temporary = None
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)
    return target
