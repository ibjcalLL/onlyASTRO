# Cheshta Bala formula acceptance gates

## Current implementation boundary

JyotiSangam now has an evidence-profile validator, reference-result comparator,
and provenance adapter for externally calculated Cheshta Bala values. The
Shadbala adapter can aggregate those supplied values while retaining their
declared formula and motion-source provenance.

**No Cheshta Bala formula or planetary-motion calculation is implemented by
these additions.** A profile passing validation is not proof that its source
is authoritative or its fixtures are independent.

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
