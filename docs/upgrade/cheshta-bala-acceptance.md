# Cheshta Bala formula acceptance gates

## Current implementation boundary

JyotiSangam now implements the BPHS Chapter 27 Cheshta Bala relationship:
- Sun: Cheshta Bala uses Ayana Bala (verse 18).
- Moon: Cheshta Bala uses Paksha Bala (verse 18).
- Mars through Saturn: the shortest angular separation between Shighrocca and
  the midpoint of mean and true longitude is divided by three (verses 24–25).

The formula is integrated with the Shadbala ledger through
`calculate_shadbala_with_derived_cheshta`. It consumes supplied ephemeris
positions and supplied Ayana/Paksha Bala; it does not calculate those inputs.
Deterministic hand-calculated vectors cover wraparound, opposition and
normalization. These are formula conformance vectors, not independent external
ephemeris fixtures. Independent source-reviewed fixtures remain a release gate.

## Required before claiming formula completion

1. Select and document a primary classical textual convention and any accepted
   variants, including explicit Sun and Moon treatment.
2. Define the motion quantity, geocentric/heliocentric frame, coordinate
   convention, time scale, epoch handling, and retrograde treatment.
3. Publish independently sourced fixtures covering direct, stationary,
   retrograde, boundary and representative planetary cases for all seven
   classical planets.
4. Verify the normalization to 0–60 virupas and conversion to rupas against
   independent implementations or authoritative worked examples.
5. Add boundary, continuity, numerical stability and regression tests.
6. Validate the production ephemeris inputs and record source/version metadata.

## Integration boundary

The adapter accepts five other Shadbala components plus seven externally
calculated Cheshta Bala values. It does not replace missing values with zero
and does not claim to calculate the remaining components.


## Implemented calculator

The formula is implemented in `core/cheshta_bala_formula.py`. The chart-level
calculator requires an explicit motion-source reference and returns its
coordinate/input limitations. Do not mark the component release-accepted until
independent external numerical fixtures and source review are complete.
