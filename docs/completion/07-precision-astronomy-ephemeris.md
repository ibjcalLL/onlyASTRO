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
- Added a coordinate API that returns both ecliptic longitude and latitude for the Sun, Moon and supported planets while preserving the existing longitude-only API shape. Lunar node latitude is explicitly represented as zero by definition; it is not treated as an independent physical-body ephemeris.
- These additions improve validation coverage, not the upstream engine's intrinsic accuracy.

## Time-scale, capture and validation upgrades

- The JPL Horizons Mars fixture comparison converts TT reference epochs back to the adapter's UTC≈UT1 Julian-Day input convention before calculating positions.
- The conversion is iterative using the same Delta-T model as the forward UTC-to-TT conversion.
- Added a maintainer-only capture utility for Horizons observer quantity 31. It preserves request parameters, retrieval timestamp, parsed epochs, raw response and the versioned API signature. Live retrieval is deliberately excluded from CI.
- Added a multi-body capture driver covering the Sun, Moon and all eight supported planets. It writes one provenance-preserving JSON fixture per selected target and allows a subset to be captured for focused reviews.
- Added an offline fixture validator that checks target, target ID, centre, observer table, quantity 31, TT epochs, coordinate ranges, increasing epochs, query metadata and API signature before comparing every fixture epoch.
- The validator now compares both longitude (circular angular difference) and latitude (linear angular difference), reporting separate maximum errors and pass/fail results for each coordinate.
- The validator explicitly converts fixture TT epochs to the adapter's UTC≈UT1 input convention before calculation. Its default 60-arcsecond threshold reflects the adapter's documented approximate one-arcminute accuracy; it is not an arcsecond-precision claim.
- The capture and validation tools are infrastructure. No new live multi-body values are checked in by this change, and this does not claim independent numerical validation beyond the existing Mars reference.
- The Mars fixture remains based on the published Swiss Ephemeris reproduction, not a newly captured API response.

## Remaining acceptance gates — not yet complete

1. Replace or supplement the approximately one-arcminute Astronomy Engine backend with a high-precision ephemeris whose accuracy, version, supported time span and licensing are appropriate for Android distribution. Evaluate JPL DE440/DE441 or a suitably licensed Swiss Ephemeris deployment; do not silently change engines or licensing.
2. Run the multi-body capture campaign and archive independently reproducible JPL Horizons observer/geometric reference datasets for every supported body (Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto and lunar nodes where supported), multiple epochs and date ranges. Preserve full query parameters, time scales, centre, frame, corrections and data provenance.
3. Execute the offline validator against those archived datasets and establish per-body/per-epoch acceptance tolerances from the chosen engine's documented accuracy.
4. Test UTC, UT1 and TT conversion against authoritative time-scale references, including leap-second transitions, historical Delta-T uncertainty and future extrapolation limits.
5. Validate apparent versus geometric positions, light-time, aberration, gravitational deflection, precession, nutation and ecliptic/equinox conventions against the exact Horizons query configuration.
6. Independently validate Lahiri ayanamsa definition, epoch, true/mean convention and nutation handling against authoritative published references.
7. Validate mean and true lunar nodes against independent reference values; the current true-node finite-difference estimate is not certified as equivalent to a JPL or Swiss Ephemeris osculating node.
8. Validate Ascendant and house cusps against independent reference calculations across latitudes, longitudes, time scales and polar/high-latitude edge cases.
9. Run complete numerical regression, performance and reproducibility tests on supported Android devices.

## Completion rule

This workstream must not be marked 100% until every supported body, time scale, date range and chart convention passes independently sourced numerical acceptance tests, the production backend and licence are approved, and Android runtime validation passes.

**Status after the current astronomy upgrades:** the Mars fixture time-scale comparison is corrected; Astronomy Engine runtime API/provenance checks, reproducible single-/multi-body capture tooling and an offline multi-epoch longitude/latitude fixture validator are present. The upstream package remains at 2.1.19, no comprehensive live multi-body reference campaign has been archived, and engine replacement plus full numerical and Android validation remain outstanding. This workstream is not 100% complete.
