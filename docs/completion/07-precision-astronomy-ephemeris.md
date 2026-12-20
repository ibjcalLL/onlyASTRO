# Precision astronomy and ephemeris — completion gates

## Current implementation baseline

- Astronomy Engine adapter calculates apparent geocentric ecliptic-of-date longitudes for Sun, Moon, Mercury through Pluto, and mean or numerically estimated true lunar node.
- UTC Julian Day is used as a UT1 proxy. TT conversion uses the Astronomy Engine Espenak–Meeus Delta-T model; DUT1 and leap-second history are not independently modelled.
- The adapter documents approximately one-arcminute accuracy and is not a JPL DE numerical integration kernel.
- Mean Lahiri polynomial and Placidus calculations have separate reference/regression foundations.
- An archived Mars observer-ephemeris reference fixture sourced from the Swiss Ephemeris documentation is present. It has three TT epochs and a 60-arcsecond tolerance.

## Astronomy Engine adapter upgrade

- The pinned PyPI release remains `astronomy-engine==2.1.19`; the public Python package has no newer published release to upgrade to as of this audit. A version bump would therefore be fabricated rather than an upgrade.
- Added a runtime contract that checks every Astronomy Engine API symbol and planetary body enum used by JyotiSangam before calculations proceed.
- Added inspectable runtime provenance: installed package version, declared ~60-arcsecond accuracy, apparent geocentric ecliptic-of-date convention, UTC≈UT1 time convention, supported planets, and an explicit `jpl_de_kernel=false` marker.
- Added regression tests for the API contract and disclosure metadata. This hardens integration and prevents silent backend/API drift; it does not improve the upstream engine's intrinsic accuracy.

## Time-scale and capture-tool upgrades

- The JPL Horizons Mars fixture comparison converts TT reference epochs back to the adapter's UTC≈UT1 Julian-Day input convention before calculating positions.
- The conversion is iterative using the same Delta-T model as the forward UTC-to-TT conversion.
- Added a maintainer-only capture utility for Horizons observer quantity 31. It preserves request parameters, retrieval timestamp, parsed epochs and raw response. Live retrieval is deliberately excluded from CI.
- Added a multi-body capture driver covering the Sun, Moon and all eight supported planets. It writes one provenance-preserving JSON fixture per selected target and allows a subset to be captured for focused reviews.
- The multi-body driver is capture infrastructure only. No new live multi-body values are checked in by this change, and it does not claim independent numerical validation.
- The Mars fixture remains based on the published Swiss Ephemeris reproduction, not a newly captured API response.

## Remaining acceptance gates — not yet complete

1. Replace or supplement the approximately one-arcminute Astronomy Engine backend with a high-precision ephemeris whose accuracy, version, supported time span and licensing are appropriate for Android distribution. Evaluate JPL DE440/DE441 or a suitably licensed Swiss Ephemeris deployment; do not silently change engines or licensing.
2. Obtain and archive independently reproducible JPL Horizons observer/geometric reference datasets for every supported body (Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto and lunar nodes where supported), multiple epochs and date ranges. Preserve full query parameters, time scales, centre, frame, corrections and data provenance.
3. Establish per-body and per-epoch acceptance tolerances from the chosen engine's documented accuracy. Do not use one-arcminute tolerance to claim arcsecond precision.
4. Test UTC, UT1 and TT conversion against authoritative time-scale references, including leap-second transitions, historical Delta-T uncertainty and future extrapolation limits.
5. Validate apparent versus geometric positions, light-time, aberration, gravitational deflection, precession, nutation and ecliptic/equinox conventions against the exact Horizons query configuration.
6. Independently validate Lahiri ayanamsa definition, epoch, true/mean convention and nutation handling against authoritative published references.
7. Validate mean and true lunar nodes against independent reference values; the current true-node finite-difference estimate is not certified as equivalent to a JPL or Swiss Ephemeris osculating node.
8. Validate Ascendant and house cusps against independent reference calculations across latitudes, longitudes, time scales and polar/high-latitude edge cases.
9. Run complete numerical regression, performance and reproducibility tests on supported Android devices.

## Completion rule

This workstream must not be marked 100% until every supported body, time scale, date range and chart convention passes independently sourced numerical acceptance tests, the production backend and licence are approved, and Android runtime validation passes.

**Status after the current astronomy upgrades:** the Mars fixture time-scale comparison is corrected; Astronomy Engine runtime API/provenance checks are present; and reproducible single- and multi-body capture tooling is available. The upstream package remains at 2.1.19, no comprehensive live multi-body reference campaign has been archived, and engine replacement plus full numerical and Android validation remain outstanding. This workstream is not 100% complete.
