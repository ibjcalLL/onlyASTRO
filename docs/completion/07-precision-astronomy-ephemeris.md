# Precision astronomy and ephemeris — completion gates

## Current baseline
A Python Astronomy Engine adapter calculates apparent geocentric planetary longitudes and mean lunar nodes. Its own module documentation describes an approximately arcminute accuracy target and explicitly says it is not a JPL DE kernel.

## Required acceptance gates
- [ ] Specify time scale handling (UTC, UT1, TT), Delta-T source, leap-second assumptions and historical validity range.
- [ ] Compare planetary positions against JPL Horizons or an independently validated high-precision ephemeris across dates, centuries and edge cases.
- [ ] Set per-body angular error tolerances and publish reproducible comparison fixtures.
- [ ] Verify apparent/geometric positions, light-time, aberration, nutation, precession and ecliptic-of-date conventions.
- [ ] Validate Lahiri ayanamsa implementation and epoch/definition against an authoritative reference.
- [ ] Define mean versus true node options and ensure Rahu/Ketu remain exactly opposite under the selected convention.
- [ ] Validate Ascendant and house cusps against an independent astronomy implementation across latitudes and polar edge cases.
- [ ] Document coverage and uncertainty rather than calling an approximation “precision” without evidence.

## Completion rule
Mark 100% only after reproducible external comparisons meet published tolerances for every supported body, date range and chart convention.