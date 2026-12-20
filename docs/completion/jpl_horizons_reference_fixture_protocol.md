# JPL Horizons reference fixture protocol

## Archived Mars fixture

`tests/fixtures/jpl_horizons_mars_2016.json` records three geocentric apparent Mars ecliptic longitudes from NASA/JPL Horizons. The values and query settings are reproduced in Swiss Ephemeris 3.00, Appendix C, §8.3.5 (Test 3).

The archived query uses:

- Target: Mars (Horizons ID 499)
- Centre: Earth geocentre (`500@399`)
- Ephemeris: observer table
- Time scale: TT; epochs are Julian Days
- Quantity 31: observer ecliptic longitude and latitude
- Apparent ecliptic of date, with the Horizons IAU 1976 precession / IAU 1980 nutation convention
- Extra precision and decimal-degree output

The original API request is encoded in the fixture's `api_parameters`. To reproduce it independently, submit those values to `https://ssd.jpl.nasa.gov/api/horizons.api` using the official GET API documented at `https://ssd.jpl.nasa.gov/doc/horizons.html`.

## What this test establishes

The test checks that the app's Mars longitude remains within 60 arcseconds of three published Horizons values. This is an initial external reference check, not a complete planetary ephemeris validation. It does not validate the Moon, other planets, lunar nodes, ayanamsha, topocentric positions, ascendant, house cusps, or ancient/future epochs.

Horizons' apparent ecliptic-of-date convention differs from modern IAU 2000/2006 conventions. Do not tighten the tolerance or combine fixtures from different frames/time scales without a documented transformation.

## Live fixture capture utilities

Use `tools/capture_jpl_horizons_fixture.py` to capture one target. Use `tools/capture_jpl_horizons_suite.py` to capture the Sun, Moon and all supported planets (or a selected subset) into separate JSON files.

Example full suite:

```sh
python tools/capture_jpl_horizons_suite.py \
  --start 2020-01-01 --stop 2020-01-04 --step 1d \
  --output-dir artifacts/jpl_horizons
```

Then validate every fixture and every epoch offline:

```sh
python tools/validate_jpl_horizons_suite.py \
  --fixture-dir artifacts/jpl_horizons \
  --tolerance-arcsec 60 \
  --report artifacts/jpl_horizons/validation-report.json
```

A manually dispatched GitHub Actions workflow, `.github/workflows/jpl-horizons-capture.yml`, performs the full ten-body capture and validation, then uploads the raw fixtures and report as a 30-day artifact. It does not automatically commit external reference data into the repository; maintainers must review API signature, query parameters, target identity, epochs, time scale and coordinate conventions before archiving fixtures. Live Horizons retrieval is intentionally excluded from ordinary CI.

The capture utility preserves the complete raw response and retrieval timestamp. The validator requires versioned API provenance, supported target/ID pairs, Earth geocentre, observer quantity 31, TT epochs, finite coordinate values, valid ranges and strictly increasing epochs. It reports longitude and latitude errors separately for every epoch.

The current archived Mars fixture remains sourced from the published Swiss Ephemeris reproduction; the capture utilities do not retroactively turn it into a fresh API capture. A live run is required before claiming multi-body independent reference coverage.
