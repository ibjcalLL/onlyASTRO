# Native-script numerology implementation

JyotiSangam now provides native-letter calculation APIs in `core/native_numerology.py`:

- Hebrew Gematria: native Hebrew letters, standard values, niqqud/punctuation ignored, plus optional Mispar Gadol final-letter values.
- Greek Isopsephy: native Greek letters, final sigma, and archaic numeral signs stigma, koppa and sampi.
- Bengali and Devanagari/Sanskrit: Katapayadi consonant encoding with script-specific input, explicit consonant audit and right-to-left digit reading. This is a historical Sanskrit encoding usable with Bengali script, not a claim of a single canonical Bengali numerology tradition.
- Numerology-specific remedy guidance: system-scoped textual/contextual study and mnemonic practices. Hebrew/Greek/Indic values are never silently mapped to Navagraha, gemstones or paid rituals.

These are complete calculation APIs but not yet wired into every existing report screen/input workflow. Hebrew/Greek results require names in those scripts; transliteration is not substituted. Interpretations are cultural/historical prompts, not validated predictions.
