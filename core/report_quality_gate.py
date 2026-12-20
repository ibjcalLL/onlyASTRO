"""Aggregate report content, provenance and Unicode checks without side effects."""
import unicodedata

_REQUIRED_PROVENANCE=("engine","zodiac","ayanamsa","time_basis","sampling","limitations")
_SCRIPT_RANGES={"Bengali":((0x0980,0x09FF),),"Devanagari":((0x0900,0x097F),),"Tamil":((0x0B80,0x0BFF),)}

def evaluate_report_quality(sections,required_sections=(),provenance=None):
    if not isinstance(sections,dict):
        raise TypeError("sections must be a mapping")
    missing=[key for key in required_sections if key not in sections or not str(sections[key] or "").strip()]
    empty=[key for key,value in sections.items() if not str(value or "").strip()]
    unicode_checks={}
    for key,value in sections.items():
        source=str(value or "")
        scripts=sorted(name for name,ranges in _SCRIPT_RANGES.items() if any(a<=ord(ch)<=b for ch in source for a,b in ranges))
        controls=[f"U+{ord(ch):04X}" for ch in source if unicodedata.category(ch)=="Cc" and ch not in "\\n\\r\\t"]
        replacements=source.count("\\ufffd")
        unicode_checks[key]={"scripts":scripts,"replacement_count":replacements,"unexpected_controls":controls,"ok":not controls and replacements==0}
    provenance_ok=(provenance is None or (isinstance(provenance,dict) and all(isinstance(provenance.get(k),str) and provenance[k].strip() for k in _REQUIRED_PROVENANCE)))
    content={"ok":not missing,"missing":missing,"empty":empty}
    unicode_ok=all(item["ok"] for item in unicode_checks.values())
    return {"ok":content["ok"] and unicode_ok and provenance_ok,"content":content,"unicode":unicode_checks,"provenance_ok":provenance_ok}
