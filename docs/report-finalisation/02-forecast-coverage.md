# Five-year forecast completeness acceptance

## Scope
The Advanced Forecast must provide a complete five-year monthly sequence: exactly 60 consecutive calendar months.

## Acceptance checks
- The first and last month match the requested start year and duration.
- Month keys are unique, ordered, and gap-free across year boundaries.
- Every month contains all supported domains: career, marriage, business, money, study, and travel.
- A missing domain is represented as unavailable, never silently replaced with a positive or negative score.
- Transit and Dasha context carry explicit date ranges and timezone labels.
- Forecast generation rejects invalid duration, date, and non-finite chart inputs.

## Required evidence
Boundary tests for leap years, December-to-January transitions, five-year windows, malformed inputs, and all six domain keys.

## Current boundary
The repository already contains a 60-month coverage test. Passing that test does not prove that all underlying astrological methods are complete or independently validated.