# Birth data and privacy lifecycle acceptance checklist

## Purpose

Requires consent and disclosure checks, minimum retention, deletion behavior, timezone/location provenance, export redaction and verification that sensitive birth details do not leak into logs.

## Acceptance gates

- Record exact conventions, source references and versions.
- Include positive, negative, boundary and missing-input tests.
- Distinguish caller-supplied data from calculated values.
- Preserve limitations; declared provenance is not independent validation.
- Link automated tests and reviewed evidence before production sign-off.

## Completion rule

This checklist is an acceptance specification, not evidence that the feature is implemented or validated. Close the gate only after implementation, tests and review evidence are present.
