# Partial-input and graceful-degradation contract

## Scope
Keep reports usable when a user has not supplied every possible data source.

## Acceptance checks
- Numerology reports do not require birth time or birthplace when their selected method does not use them.
- Palmistry reports use only manually supplied observations unless a separately validated recognition capability is explicitly enabled.
- Astrology-dependent reports explain which missing birth fields prevent reliable calculation.
- Combined reports label each domain independently as available, partial, or unavailable.
- A failure in one domain does not erase valid output from another domain.
- The report never fills missing inputs with guessed values.

## Required evidence
A matrix of input combinations covering astrology-only, numerology-only, palmistry-only, and mixed partial cases in all supported report languages.