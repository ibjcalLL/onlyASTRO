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

The original API request is encoded in the fixture's `api_parameters`. To reproduce it independently, submit those values to `https://ssd-api.jpl.nasa.gov/api/horizons.api` using the official GET API documented at https://ssd-api.jpl.nasa.gov/doc/horizons.html.

## What this test establishes

The test checks that the app's Mars longitude remains within 60 arcseconds of three published Horizons values. This is an initial external reference check, not a complete planetary ephemeris validation. It does not validate the Moon, other planets, lunar nodes, ayanamsha, topocentric positions, ascendant, house cusps, or ancient/future epochs.

Horizons' apparent ecliptic-of-date convention differs from modern IAU 2000/2006 conventions. Do not tighten the tolerance or combine fixtures from different frames/time scales without a documented transformation.

## Live fixture capture utilities

Use `tools/capture_jpl_horizons_fixture.py` to capture one target. Use `tools/capture_jpl_horizons_suite.py` to capture the Sun, Moon and all supported planets (or a selected subset) into separate JSON files.

Example full suite:

```sh
python tools/capture_jpl_horizons_suite.py \
  --start 2020-01-01 --stop 2020-01-03 --step 1d \
  --output-dir tests/fixtures/jpl_horizons
```

Example focused subset:

```sh
python tools/capture_jpl_horizons_suite.py \
  --start 2016-10-25 --stop 2016-10-28 --step 1d \
  --bodies Mars Moon --output-dir tests/fixtures/jpl_horizons
```

Run these only as intentional maintainer actions. Review the returned API signature, query parameters, target identity, epochs, time scale and coordinate conventions before committing captured fixtures. Live Horizons retrieval is not part of ordinary CI. Offline tests cover query construction, parsing and suite orchestration.

The current archived Mars fixture remains sourced from the published Swiss Ephemeris reproduction; the capture utilities do not retroactively turn it into a fresh API capture. No multi-body reference values are claimed until actual responses have been captured, reviewed and checked in.
