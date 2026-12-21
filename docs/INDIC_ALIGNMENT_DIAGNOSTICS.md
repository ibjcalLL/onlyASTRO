# Indic alignment diagnostics

The `core.indic_alignment` module adds a Unicode-level diagnostic layer for
Bengali and Devanagari. It classifies code points (including virama, combining
marks and vowel signs), exposes conservative cluster groupings, and reports
code-point offsets and roles for regression tests.

This is deliberately **not** a glyph encoder or a shaping implementation.
It never reorders, transliterates, substitutes or deletes characters.
Android TextView/HarfBuzz remains responsible for OpenType glyph selection,
reph/ra-kar formation, conjunct ligatures, mark attachment and positioning.

The cluster grouping is a conservative diagnostic helper, not a complete
implementation of Unicode Standard Annex #29. Consumers requiring standards-
conformant grapheme boundaries should use a UAX #29 implementation. Python
string offsets are reported; Android spans still require UTF-16 offsets.

Legacy encodings (including ISCII and vendor-specific Bengali encodings) are
out of scope for this foundation. Each codec must be specified and tested
against a published mapping before conversion is enabled. Lossy or ambiguous
decoding must be reported, never silently guessed.
