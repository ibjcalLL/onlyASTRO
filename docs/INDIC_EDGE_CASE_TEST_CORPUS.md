# Indic edge-case regression corpus

This corpus verifies source-sequence recognition and source-offset preservation.
It intentionally does not assert a single glyph shape: OpenType features and
the selected font determine glyph substitution and positioning through
HarfBuzz/Android.

The current recognizers cover common Bengali reph, ra-phala and ya-phala,
and Devanagari reph, rakar, nukta and Vedic-mark code points. This corpus
adds multiple-sequence, incomplete-sequence, joiner and mark-preservation
cases. It is not a complete Unicode grapheme-break conformance suite.
