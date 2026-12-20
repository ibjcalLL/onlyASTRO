# Export lifecycle and temporary-file management

## Scope
Define safe and recoverable PDF export behavior.

## Acceptance checks
- Export writes to a temporary file and publishes the final file only after validation succeeds.
- Repeated export requests do not collide or expose incomplete artifacts.
- Cancellation and process interruption clean up app-managed temporary files.
- A completed export reports its exact destination and file size.
- Storage-full and permission failures produce actionable messages.
- Existing user files are never silently overwritten.

## Required evidence
Unit tests for atomic publication and duplicate requests, plus Android tests for cancellation, process death, storage exhaustion, and destination conflicts.