# JyotiSangam language-processing contract

JyotiSangam has two separate language-processing workflows. They must not be merged.

## 1. Mantra display: script transcription, not translation

The Sanskrit Devanagari mantra in the remedy catalogue is authoritative. Display exactly these three representations, in this order:

1. Sanskrit original in Devanagari.
2. The same Sanskrit text transcribed into Bengali script.
3. The same Sanskrit text in English Roman letters, using the catalogue's reviewed Roman form.

Do not translate mantra words or meanings. Do not add a Hindi mantra row to this three-form display. Bengali transcription is performed by `core.mantra_transliteration.transcribe_sanskrit_to_bengali`; the Roman form remains the catalogue's `roman` value. Existing reviewed Bengali catalogue values take precedence over generated transcription.

## 2. Report language filter: semantic translation

Report generation uses the selected report language:

- `en`: report content in English.
- `bn`: report content translated into Bengali.
- `hi`: report content translated into Hindi.

This is semantic translation of report headings and explanatory prose, not script conversion. The report localization pipeline belongs to `core.output_localization.localize_report_output`. Calculated numbers, dates, astronomical values and user-entered data must be preserved.

## 3. Separation rules

- Mantra transcription must never call report translation.
- Report translation must never be used to generate mantra script variants.
- Tests for the two workflows remain separate.
- Kundali Generation remains a separate workflow from Report Generation.
