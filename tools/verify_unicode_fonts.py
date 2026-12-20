"""Fail the Android build if scheduled-language fonts miss required glyphs."""
from pathlib import Path
from fontTools.ttLib import TTFont
from core.indic_languages import FONT_FILES, LANGUAGES

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "NotoSans.ttf": {0x0020, 0x0041, 0x0061, 0x00E9, 0x2014, 0x20B9},
    "NotoSansArabic.ttf": {0x0627, 0x0644, 0x0645, 0x064A, 0x06CC, 0x06A9},
    "NotoSansBengali.ttf": {0x0985, 0x09B0, 0x09B7, 0x09BE, 0x09CB, 0x09CD},
    "NotoSansDevanagari.ttf": {0x0905, 0x0915, 0x0930, 0x093E, 0x094D, 0x0964},
    "NotoSerifDevanagari.ttf": {0x0905, 0x0915, 0x0930, 0x093E, 0x094D, 0x0964, 0x1CD0, 0x1CD2, 0x1CD3},
    "TiroDevanagariSanskrit.ttf": {0x0905, 0x0915, 0x0930, 0x093E, 0x094D, 0x0964, 0x1CD0, 0x1CD2, 0x1CD3, 0x0951, 0x0952},
    "NotoSansGujarati.ttf": {0x0A85, 0x0A95, 0x0AB0, 0x0ABE, 0x0ACD},
    "NotoSansGurmukhi.ttf": {0x0A05, 0x0A15, 0x0A30, 0x0A3E, 0x0A4D},
    "NotoSansKannada.ttf": {0x0C85, 0x0C95, 0x0CB0, 0x0CBE, 0x0CCD},
    "NotoSansMalayalam.ttf": {0x0D05, 0x0D15, 0x0D30, 0x0D3E, 0x0D4D},
    "NotoSansMeeteiMayek.ttf": {0xABC0, 0xABC9, 0xABCA, 0xABED},
    "NotoSansOlChiki.ttf": {0x1C5A, 0x1C5B, 0x1C5C, 0x1C5D},
    "NotoSansOriya.ttf": {0x0B05, 0x0B15, 0x0B30, 0x0B3E, 0x0B4D},
    "NotoSansTamil.ttf": {0x0B85, 0x0B95, 0x0BB0, 0x0BBE, 0x0BCD},
    "NotoSansTelugu.ttf": {0x0C05, 0x0C15, 0x0C30, 0x0C3E, 0x0C4D},
}

UI_REQUIRED = {
    "NotoSansArabicUI.ttf": REQUIRED["NotoSansArabic.ttf"],
    "NotoSansBengaliUI.ttf": REQUIRED["NotoSansBengali.ttf"],
    "HindSiliguri-Regular.ttf": REQUIRED["NotoSansBengali.ttf"],
    "HindSiliguri-Bold.ttf": REQUIRED["NotoSansBengali.ttf"],
    "Mukta-Regular.ttf": REQUIRED["NotoSansDevanagari.ttf"],
    "Mukta-Bold.ttf": REQUIRED["NotoSansDevanagari.ttf"],
    "MuktaVaani-Regular.ttf": REQUIRED["NotoSansGujarati.ttf"],
    "MuktaVaani-Bold.ttf": REQUIRED["NotoSansGujarati.ttf"],
    "MuktaMahee-Regular.ttf": REQUIRED["NotoSansGurmukhi.ttf"],
    "MuktaMahee-Bold.ttf": REQUIRED["NotoSansGurmukhi.ttf"],
    "MuktaMalar-Regular.ttf": REQUIRED["NotoSansTamil.ttf"],
    "MuktaMalar-Bold.ttf": REQUIRED["NotoSansTamil.ttf"],
    "BalooDa2.ttf": REQUIRED["NotoSansBengali.ttf"],
    "NotoSansDevanagariUI.ttf": REQUIRED["NotoSansDevanagari.ttf"],
    "NotoSansGujaratiUI.ttf": REQUIRED["NotoSansGujarati.ttf"],
    "NotoSansGurmukhiUI.ttf": REQUIRED["NotoSansGurmukhi.ttf"],
    "NotoSansKannadaUI.ttf": REQUIRED["NotoSansKannada.ttf"],
    "NotoSansMalayalamUI.ttf": REQUIRED["NotoSansMalayalam.ttf"],
    "NotoSansOriyaUI.ttf": REQUIRED["NotoSansOriya.ttf"],
    "NotoSansTamilUI.ttf": REQUIRED["NotoSansTamil.ttf"],
    "NotoSansTeluguUI.ttf": REQUIRED["NotoSansTelugu.ttf"],
}

if len(LANGUAGES) != 22:
    raise SystemExit(f"Expected exactly 22 Scheduled Languages; found {len(LANGUAGES)}")

# Every scheduled language must resolve through a declared primary script,
# and every listed alternate script must have a bundled document font.
for code, language in LANGUAGES.items():
    if language.code != code or language.primary_script not in language.scripts:
        raise SystemExit(f"Invalid language/script declaration: {code}")
    missing_scripts = set(language.scripts) - set(FONT_FILES)
    if missing_scripts:
        raise SystemExit(
            f"{code} ({language.english_name}) has no font mapping for: "
            + ", ".join(sorted(missing_scripts))
        )
    if language.primary_script not in FONT_FILES:
        raise SystemExit(f"{code} has no primary-script font mapping.")

if set(FONT_FILES.values()) - set(REQUIRED):
    raise SystemExit("Every registered font must have a glyph-coverage verification set.")

for filename, codepoints in REQUIRED.items():
    path = ROOT / "assets" / "fonts" / filename
    minimum_size = 10_000 if filename in {"NotoSansMeeteiMayek.ttf", "NotoSansOlChiki.ttf"} else 30_000
    if not path.is_file() or path.stat().st_size < minimum_size:
        raise SystemExit(f"Unicode font is missing or unexpectedly small: {path}")
    font = TTFont(str(path), lazy=True)
    cmap = set()
    for table in font["cmap"].tables:
        cmap.update(table.cmap)
    missing = sorted(codepoints - cmap)
    font.close()
    if missing:
        formatted = ", ".join(f"U+{point:04X}" for point in missing)
        raise SystemExit(f"{filename} is missing required script glyphs: {formatted}")
    print(f"Verified {filename}: {len(codepoints)} required glyphs present.")

for filename, codepoints in UI_REQUIRED.items():
    path = ROOT / "assets" / "fonts" / filename
    if not path.is_file() or path.stat().st_size < 30_000:
        raise SystemExit(f"Noto UI font is missing or unexpectedly small: {path}")
    font = TTFont(str(path), lazy=True)
    cmap = set()
    for table in font["cmap"].tables:
        cmap.update(table.cmap)
    missing = sorted(codepoints - cmap)
    font.close()
    if missing:
        formatted = ", ".join(f"U+{point:04X}" for point in missing)
        raise SystemExit(f"{filename} is missing required UI glyphs: {formatted}")
    print(f"Verified UI font {filename}: {len(codepoints)} required glyphs present.")

symbols = ROOT / "assets" / "fonts" / "NotoSansSymbols2.ttf"
if not symbols.is_file() or symbols.stat().st_size < 30_000:
    raise SystemExit(f"Noto symbols fallback is missing or unexpectedly small: {symbols}")
license_dir = ROOT / "assets" / "fonts" / "licenses"
licenses = list(license_dir.glob("*-OFL.txt"))
if len(licenses) < 19 or any(item.stat().st_size < 500 for item in licenses):
    raise SystemExit("Noto Open Font License files are missing or incomplete.")
print(f"Verified Noto Sans Symbols 2 and {len(licenses)} OFL license files.")
print("Verified registry: all 22 Scheduled Languages are mapped to supported script fonts.")

