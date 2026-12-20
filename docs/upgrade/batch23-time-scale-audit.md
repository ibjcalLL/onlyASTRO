# UTC, UT1 and TT validation checklist

## Purpose

Defines UTC/UT1/TT conversion checks, DUT1 source/version requirements, leap-second boundary cases, round-trip tolerances and explicit handling of unavailable DUT1. Zero-DUT1 remains an approximation.

## Acceptance gates

- Record exact conventions, source references and versions.
- Include positive, negative, boundary and missing-input tests.
- Distinguish caller-supplied data from calculated values.
- Preserve limitations; declared provenance is not independent validation.
- Link automated tests and reviewed evidence before production sign-off.

## Completion rule

This checklist is an acceptance specification, not evidence that the feature is implemented or validated. Close the gate only after implementation, tests and review evidence are present.
