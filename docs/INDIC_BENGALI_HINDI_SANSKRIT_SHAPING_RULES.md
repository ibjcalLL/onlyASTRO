# Bengali, Hindi and Sanskrit shaping rules

## Rendering contract

1. Store source text as Unicode and normalize to NFC at application boundaries.
2. Preserve the logical Unicode sequence. Never move a pre-base vowel sign to the
   left of its consonant in the stored string.
3. Shape complete script runs with Android TextView/HarfBuzz and a font whose
   OpenType GSUB/GPOS tables support the required script.
4. Keep combining marks, virama, ZWJ and ZWNJ in the same font run as their
   grapheme/orthographic cluster.
5. Select the language/font explicitly where Devanagari is ambiguous:
   Hindi uses Noto Sans Devanagari; Sanskrit uses Tiro Devanagari Sanskrit.
6. Do not use FBUD rectangle offsets as the production glyph-positioning engine.
   FBUD may be used for diagnostics only.

## Bengali (Bengali script, language tag bn)

- Bengali vowel signs are encoded after the base consonant in logical order.
  For example, ক + ি is কি; the font/shaper performs visual pre-base placement.
- Reph is represented by র + ্ at the start of a consonant cluster, followed by
  the cluster consonant(s). The shaper determines its final visual position.
- Ya-phala is represented by ্ + য as the final member of a consonant cluster.
  For example, ক্য is ক + ্ + য and ক্যা is ক + ্ + য + া.
- Ra-phala is represented by a consonant + ্ + র, for example ক্র.
- Do not replace these sequences with presentation-form code points or manually
  move the signs. ZWJ/ZWNJ must be preserved when explicitly supplied.
- Bengali does not use the same above-base vowel-mark model as Devanagari.
  Script-specific OpenType positioning must be used rather than generic FBUD
  assumptions.

## Hindi (Devanagari script, language tag hi)

- Devanagari dependent vowel signs follow their base consonant in logical
  Unicode order. The short-i sign (ि) is visually reordered by the shaper.
- Consonant conjuncts use consonant + virama + consonant sequences, such as
  क्ष and त्र. Reph uses र + ् at the beginning of the syllable cluster;
  rakar uses consonant + ् + र.
- Nukta and combining marks remain attached to the relevant grapheme.
- Preserve ZWJ/ZWNJ because they can request different half-form/visible-virama
  behavior. Never strip joiners during cleanup.

## Sanskrit (Devanagari script, language tag sa)

- Sanskrit and Hindi share the Devanagari Unicode block; the block alone cannot
  identify the language. Pass the semantic language tag sa when known.
- Use Tiro Devanagari Sanskrit for Sanskrit text; use Noto Sans Devanagari for
  Hindi text. Vedic Sanskrit marks in U+1CD0–U+1CFF require a font with coverage
  and correct mark positioning.
- Preserve accent/combining marks in their original logical sequence. Do not
  approximate Vedic accents with ordinary Latin combining marks or pixel offsets.
- Ordinary Sanskrit without Vedic accents still needs the explicit sa language
  tag if the specialist font is required.

## Test corpus and acceptance

The automated corpus in tests/test_indic_language_shaping.py includes:
- Bengali vowel signs, ya-phala, ra-phala, reph-like and conjunct examples.
- Hindi matras, conjuncts, reph/rakar, nukta and joiner sequences.
- Sanskrit mantras, conjuncts and Vedic accent examples.

Automated tests prove text preservation and font-run policy, not visual output.
Release acceptance must also render these samples on Android using the exact
bundled fonts and compare screenshots for mark placement, overlap, clipping,
baseline consistency, line height and wrapping. Test the smallest supported
font size and the actual report, settings, footer and mantra display surfaces.

## Source references

- Unicode Bengali FAQ and Unicode Core Specification, Chapter 12: Bengali
  ya-phala and its Unicode sequences.
- Microsoft OpenType Bengali script development notes: syllable-level shaping,
  reph and matra reordering.
- HarfBuzz OpenType shaping models: the Indic shaping model covers Bengali and
  Devanagari and delegates glyph substitution/positioning to OpenType features.


## Additional orthographic details incorporated

- Bengali U+09CB (ো) and U+09CC (ৌ) are single encoded vowel-sign characters
  in NFC; their canonical decompositions are multi-part (ে + া and ে + ৗ).
  Preserve the NFC text and let the shaping engine position the glyph components.
- Devanagari dependent vocalic-r signs include U+0943 (ृ) and U+0944 (ॄ);
  vocalic-l signs include U+0962 (ॢ) and U+0963 (ॣ). These are distinct from
  independent vowels and should be classified separately.
- Devanagari Vedic signs include characters in U+0951–U+0954 and the Vedic
  Extensions block U+1CD0–U+1CFF. Font coverage and mark attachment must be
  tested with the actual Sanskrit font.
- A script block does not identify the language: Bengali text uses Bengali
  script; Hindi and Sanskrit may both use Devanagari. Keep semantic language
  metadata separate from script detection.
- The akshara analysis module is diagnostic and lossless. It must retain spaces,
  punctuation, join controls and unsupported codepoints. Its structural checks
  are not a complete linguistic orthography validator.
- The presence of a consonant cluster does not imply one fixed rendering style.
  Half forms, stacked forms, reph, ra-phala/rakar, ya-phala and ligatures are
  font- and context-dependent OpenType shaping outcomes, not hard-coded glyph
  coordinates.
- The shorthand “consonants + virama chain + optional nukta + vowel + modifier”
  is only a starting grammar. Nukta belongs with the relevant consonant;
  actual ordering and permissible sequences must follow Unicode normalization
  and script-specific orthographic conventions.
