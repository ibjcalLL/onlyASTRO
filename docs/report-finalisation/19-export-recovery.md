# Export error recovery and artifact validation

## Scope
Ensure failed exports recover safely and successful artifacts are valid.

## Acceptance checks
- Validate file existence, non-zero size, PDF signature, and parseability before reporting success.
- Handle missing fonts, renderer exceptions, storage errors, and interrupted writes.
- Preserve the readable in-app report when PDF export fails.
- Provide a retry path without duplicating or corrupting existing exports.
- Record diagnostic context without logging personal report contents or birth details.

## Required evidence
Fault-injection tests for each failure class, PDF parser checks, and Android recovery tests.