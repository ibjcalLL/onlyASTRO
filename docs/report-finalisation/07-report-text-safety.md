# Report text normalization and safe rendering

## Scope
Define a safe boundary between generated report text and UI/PDF presentation.

## Acceptance checks
- Unicode text is normalized consistently without deleting meaningful characters.
- Presentation markup is stripped or escaped before plain-text export.
- User-provided text cannot inject Kivy markup or ReportLab paragraph tags.
- Script-run boundaries preserve supplementary Unicode characters.
- Clipboard, in-app view, and export use the same normalized textual content.
- Unsupported shaping is surfaced as a renderer limitation, not silently described as correct.

## Required evidence
Tests with Bengali conjuncts, Devanagari combining marks, emoji/supplementary characters, bracket-like user text, and markup-looking input.