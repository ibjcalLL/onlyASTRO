# Multilingual report content parity

## Scope
Validate English, Bengali, and Hindi report generation beyond translation-key parity.

## Acceptance checks
- All report modes have localized titles, section labels, explanations, disclaimers, and unavailable-state messages.
- Dynamic values and user-provided names remain intact when embedded in translated text.
- Placeholder names and counts match across language catalogues.
- Dates, numbers, signs, planet names, and units follow a documented locale policy.
- No raw markup, untranslated internal keys, or accidental mixed-script fragments appear in user-facing output.

## Required evidence
Golden text fixtures for every report mode and language, placeholder parity checks, and human review by competent Bengali and Hindi reviewers.

## Limitation
Automated key parity is not proof of translation accuracy, cultural appropriateness, or correct script rendering.