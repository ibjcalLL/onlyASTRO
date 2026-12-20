"""Audit translated report dictionaries for missing and empty keys."""
def audit_language_parity(translations, required_languages=("en", "bn", "hi")):
    if not isinstance(translations, dict):
        raise TypeError("translations must be a mapping")
    missing_languages = [lang for lang in required_languages if lang not in translations]
    if missing_languages:
        return {"ok": False, "missing_languages": missing_languages, "missing_keys": {}, "empty_values": {}}
    reference = set(translations[required_languages[0]])
    missing_keys, empty_values = {}, {}
    for lang in required_languages:
        values = translations[lang]
        if not isinstance(values, dict):
            raise TypeError(f"translation for {lang} must be a mapping")
        missing_keys[lang] = sorted(reference - set(values))
        empty_values[lang] = sorted(key for key in reference & set(values) if not str(values[key]).strip())
    ok = not any(missing_keys.values()) and not any(empty_values.values())
    return {"ok": ok, "missing_languages": [], "missing_keys": missing_keys, "empty_values": empty_values}
