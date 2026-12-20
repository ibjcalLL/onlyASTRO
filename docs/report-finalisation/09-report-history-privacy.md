# Report history privacy and retention

## Scope
Protect personal birth details and report content stored in report history.

## Acceptance checks
- History storage location and backup behavior are documented.
- Sensitive birth details are not copied into filenames, logs, analytics, or crash messages.
- Exported files use app-private temporary locations until the user explicitly shares or saves them.
- Deletion behavior covers the stored report and any app-managed temporary copy.
- Retention and user-controlled deletion are disclosed in the app.
- Any cloud sync or external transmission is explicit, consent-based, and disabled unless supported and disclosed.

## Required evidence
Android storage inspection, log review, backup-rule review, and deletion tests on supported Android versions.

## Privacy boundary
Do not claim secure erasure from flash storage; verify the actual storage and backup implementation before making privacy claims.