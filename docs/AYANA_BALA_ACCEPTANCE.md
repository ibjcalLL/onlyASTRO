# Ayana Bala implementation acceptance

## Current status

Ayana Bala is a required eighth factor in the Kala Bala ledger, but this repository does not yet contain a validated calculator. The aggregation layer must continue to report Kala Bala as partial whenever `ayana_bala` is absent. Do not fill the factor with zero and do not infer it from an unlabelled declination value.

## Why a formula is not guessed

Classical implementations can differ in their treatment of declination, ecliptic versus equatorial coordinates, northern/southern motion, planet-specific polarity, and the reference convention used to scale strength. A generic linear mapping may be mathematically tidy but would not establish a correct traditional rule.

## Required inputs before implementation

1. A named textual or school-specific convention and an explicit citation/reference table.
2. The coordinate definition and epoch for declination (including apparent/geometric and true/mean choices where relevant).
3. Planet-specific rule for which declination direction increases strength.
4. The exact scaling, bounds and units in virupas, including handling of the Sun and Moon.
5. Independent reference charts or tabulated examples with source provenance.
6. Boundary tests at zero declination, extrema, sign changes, and values just inside/outside accepted ranges.
7. End-to-end tests proving the result enters the Kala Bala pipeline only under the same convention as the other seven factors.

## Release gate

Until the above evidence exists, `assemble_kala_bala_calculations` must keep Ayana Bala in `missing_factors` and must not produce a complete eight-factor aggregate. This is an intentional correctness safeguard, not a completed Ayana Bala implementation.
