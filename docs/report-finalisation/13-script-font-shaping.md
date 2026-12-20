# Bengali and Hindi font shaping acceptance

## Scope
Verify complex-script rendering across PDF and Android report views.

## Acceptance checks
- Bengali conjuncts, reph, vowel signs, and combining marks render in correct visual order.
- Devanagari conjuncts, matras, nukta, and combining marks render correctly.
- Font fallback does not split grapheme clusters or replace glyphs with tofu boxes.
- Line wrapping respects grapheme clusters and does not detach marks.
- Embedded PDF fonts preserve the intended glyph coverage.
- Rendering is reviewed on actual Android devices, not only desktop previews.

## Required evidence
Curated script fixtures, font coverage checks, PDF page images, and device screenshots reviewed by competent native-script readers.

## Limitation
Automated Unicode tests cannot certify typographic correctness or linguistic quality.