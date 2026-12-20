# Forecast date and period semantics

## Scope
Make the time basis of each forecast statement explicit and reproducible.

## Acceptance checks
- Each monthly row identifies its calendar year and month.
- Transit snapshots disclose the sampling instant and timezone.
- Ingress events use UTC timestamps and identify direction.
- Dasha intervals use explicit start/end instants and disclose the year-length convention.
- A report distinguishes a monthly planning window from an exact event date or auspicious muhurta.
- Missing Dasha/transit coverage is labelled as unavailable rather than inferred.

## Required evidence
Tests for UTC serialization, inclusive/exclusive interval boundaries, year rollover, timezone conversion, and missing-period labels.

## Safety and interpretation
Forecast content is traditional reflective guidance, not a guaranteed event, probability, or substitute for practical decision-making.