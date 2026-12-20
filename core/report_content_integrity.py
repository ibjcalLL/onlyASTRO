"""Content integrity checks for generated report sections."""
import unicodedata

def inspect_report_sections(sections, required_sections=()):
    if not isinstance(sections, dict):
        raise TypeError("sections must be a mapping")
    missing = [name for name in required_sections if name not in sections or not str(sections[name] or "").strip()]
    empty = [name for name, value in sections.items() if not str(value or "").strip()]
    invalid_unicode = []
    for name, value in sections.items():
        text = str(value or "")
        if "\ufffd" in text or any(unicodedata.category(ch) == "Cs" for ch in text):
            invalid_unicode.append(name)
    return {"ok": not missing and not invalid_unicode, "missing": missing, "empty": empty, "invalid_unicode": invalid_unicode}

def require_report_sections(sections, required_sections=()):
    result = inspect_report_sections(sections, required_sections)
    if not result["ok"]:
        raise ValueError("report content failed integrity validation: " + repr(result))
    return result
