# Report content integrity and provenance

## Scope
Ensure generated report statements can be traced to supplied inputs and calculation outputs.

## Acceptance checks
- Every numeric result identifies its source method and input scope.
- User-entered palm observations are distinguished from measured or automatically recognized features.
- Unsupported fields are omitted or labelled unavailable; no default value is presented as an observation.
- Comparative synthesis preserves domain-level evidence and does not count repeated evidence as independent corroboration.
- Remedy recommendations disclose their traditional basis and avoid guaranteed outcomes.
- Empty or malformed inputs produce a clear unavailable state, not fabricated narrative.

## Required evidence
Fixture-based tests for empty, partial, conflicting, and complete input sets; traceability assertions for representative report sections.

## Current boundary
Existing comparative-report tests cover several evidence and partial-input cases. This matrix defines the wider report-level integrity gate.