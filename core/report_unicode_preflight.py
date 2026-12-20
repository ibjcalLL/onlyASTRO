"""Preflight checks for Unicode text before PDF export."""
import unicodedata
SCRIPT_RANGES={"Bengali":((0x0980,0x09FF),),"Devanagari":((0x0900,0x097F),),"Tamil":((0x0B80,0x0BFF),)}
def inspect_unicode_text(text):
 source=str(text or "")
 scripts={name for name,ranges in SCRIPT_RANGES.items() if any(a<=ord(ch)<=b for ch in source for a,b in ranges)}
 controls=[f"U+{ord(ch):04X}" for ch in source if unicodedata.category(ch)=="Cc" and ch not in "\n\r\t"]
 replacements=source.count("\ufffd")
 return {"scripts":sorted(scripts),"replacement_count":replacements,"unexpected_controls":controls,"ok":replacements==0 and not controls}
