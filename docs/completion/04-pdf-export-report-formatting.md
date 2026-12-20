# PDF export and report formatting — completion gates

## Current baseline
The export module normalizes Unicode, registers available script fonts, formats metadata and report paragraphs, and includes an Android native-shaped image path for complex scripts. The Android image path trades selectable text for rendering fidelity.

## Required acceptance gates
- [ ] Test every report mode, language and report length, including 60-month output and large metadata.
- [ ] Verify page breaks, orphan/widow handling, margins, headers/footers, page numbering and long unbroken strings.
- [ ] Test Bengali and Devanagari conjunct shaping and fallback glyphs on physical Android devices.
- [ ] Verify PDF metadata, output directory permissions, filenames, overwrite behaviour and cleanup after failures.
- [ ] Verify selectable/searchable text behaviour and disclose rasterized pages where used.
- [ ] Test malformed markup, XML-sensitive characters, Unicode normalization and embedded font availability.
- [ ] Compare generated PDFs with approved visual baselines and inspect with at least two PDF viewers.
- [ ] Confirm exports are user initiated and that clearing session history does not delete exported files.

## Completion rule
Mark 100% only after all report/language combinations pass visual, content, accessibility and file-lifecycle checks on target devices.