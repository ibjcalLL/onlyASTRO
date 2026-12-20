# Report history lifecycle acceptance

## Scope
Define reliable report-history behavior from creation through deletion.

## Acceptance checks
- A report is added to history only after generation completes successfully.
- History entries preserve report type, language, creation time, and a stable identifier.
- Opening a history entry displays the stored report, not a newly recalculated result.
- Duplicate taps or retries do not create duplicate entries for the same completed generation.
- Failed, cancelled, and empty generations are not stored as successful reports.
- Deleting an entry updates visible history immediately and remains deleted after app restart.

## Required evidence
Storage-level unit tests and Android restart tests covering create, read, duplicate, delete, and recovery flows.

## Current boundary
This is a lifecycle acceptance contract. It does not assert that every storage and restart behavior is already implemented.