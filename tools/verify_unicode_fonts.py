"""Fail the Android build if bundled Unicode fonts miss required script glyphs."""
from pathlib import Path
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "assets/fonts/NotoSans.ttf": {0x0020, 0x0041, 0x0061, 0x00E9, 0x2014, 0x20B9},
    "assets/fonts/NotoSansBengali.ttf": {
        0x0985, 0x09B0, 0x09B7, 0x09BE, 0x09CB, 0x09CD,
    },
    "assets/fonts/NotoSansDevanagari.ttf": {
        0x0905, 0x0915, 0x0930, 0x093E, 0x094D, 0x0964,
    },
    # Sanskrit uses a dedicated serif Devanagari face with Vedic extensions.
    "assets/fonts/NotoSerifDevanagari.ttf": {
        0x0905, 0x0915, 0x0930, 0x093E, 0x094D, 0x0964,
        0x1CD0, 0x1CD2, 0x1CD3,
    },
}

for relative, codepoints in REQUIRED.items():
    path = ROOT / relative
    if not path.is_file() or path.stat().st_size < 100_000:
        raise SystemExit(f"Unicode font is missing or unexpectedly small: {path}")
    font = TTFont(str(path), lazy=True)
    cmap = set()
    for table in font["cmap"].tables:
        cmap.update(table.cmap)
    missing = sorted(codepoints - cmap)
    font.close()
    if missing:
        formatted = ", ".join(f"U+{point:04X}" for point in missing)
        raise SystemExit(f"{relative} is missing required script glyphs: {formatted}")
    print(f"Verified {relative}: {len(codepoints)} required script glyphs present.")
