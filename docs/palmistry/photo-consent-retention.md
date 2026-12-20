# Palm photograph consent and retention policy

## Required consent
Before selecting or analysing a palm photograph, explain the purpose, local processing behaviour, optional nature of the feature, and limits of automated recognition. Obtain an affirmative, purpose-specific action; do not treat opening the screen as consent.

## Data minimization
- Prefer on-device processing; do not upload photographs by default.
- Do not request contacts, location, or unrelated device permissions.
- Do not embed photographs in logs, analytics, crash reports, or exported reports unless the user separately opts in.
- Keep derived observations separate from the original image.

## Retention and deletion
The feature must disclose whether an image is kept after analysis. Default to transient processing and discard temporary copies after the result is produced. If a future feature persists images, require explicit opt-in, a visible retention period, and a user-accessible deletion action.

## Scope and safety
Palm images are not identity verification and must not be used to infer health, protected traits, or guaranteed life outcomes. Uncertain visual results must remain unknown and require human review.

## Release gate
Do not ship persistent image storage or remote transfer until consent, deletion, access control, and privacy tests cover the actual implementation.