# Forecast and monthly coverage acceptance checklist

## Purpose

Defines five-year and 60-month coverage, date-boundary behavior, transit/dasha provenance, missing-data handling, deterministic output and regression expectations. Coverage alone does not establish predictive validity.

## Acceptance gates

- Record the exact convention, source reference and version used by each fixture or content entry.
- Include positive, negative, boundary and missing-input cases where applicable.
- Keep caller-supplied data distinct from values calculated by the application.
- Preserve explicit limitations; do not convert an approximation or declared provenance into a claim of independent validation.
- Link automated tests and reviewed evidence before marking the workstream production-ready.

## Completion rule

This checklist is an acceptance specification, not evidence that the underlying feature is implemented or validated. Close the gate only after the required implementation, automated tests and review evidence are present in the repository.
