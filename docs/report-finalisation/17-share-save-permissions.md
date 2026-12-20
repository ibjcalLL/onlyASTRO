# PDF save and share permission handling

## Scope
Ensure users control where reports are saved and with whom they are shared.

## Acceptance checks
- Use Android-supported document creation and content URI sharing flows.
- Do not expose raw private filesystem paths to other apps.
- Grant temporary read access only to intended recipients.
- Sharing is initiated only by an explicit user action.
- Denied, cancelled, or unavailable share targets do not corrupt the stored report.
- File names are descriptive but avoid birth details or other unnecessary personal data.

## Required evidence
Android integration tests for save, share, cancellation, permission denial, and URI access on supported OS versions.