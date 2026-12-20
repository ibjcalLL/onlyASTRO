# Batch 1 report finalisation exit gate

## Purpose
Provide a single review checklist for report-generation, forecast, content-integrity, multilingual, and history work.

## Exit criteria
- [ ] Every report mode maps to the intended generator and has a representative output fixture.
- [ ] Five-year forecast coverage is exactly 60 consecutive months.
- [ ] Every forecast domain and date field has a defined missing-data behavior.
- [ ] Report claims can be traced to inputs or calculation outputs.
- [ ] Partial-input combinations degrade gracefully without invented data.
- [ ] English, Bengali, and Hindi content has automated parity and human review.
- [ ] Unicode normalization and markup handling are covered by adversarial fixtures.
- [ ] Report-history create/read/delete behavior is tested across app restart.
- [ ] History privacy, temporary exports, and retention behavior are documented and verified.
- [ ] CI results are green for the batch and no test is silently skipped.

## Release rule
A checked box requires an attached test result, review record, or device evidence. Documentation alone is not proof of implementation.

## Handoff to Batch 2
Batch 2 covers PDF production, pagination, accessibility, Android visual testing, export lifecycle, and complete end-to-end acceptance.