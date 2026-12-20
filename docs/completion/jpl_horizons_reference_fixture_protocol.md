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

The original API request is encoded in the fixture's `api_parameters`. To reproduce it independently, submit those values to `https://ssd.jpl.nasa.gov/api/horizons.api` using the official GET API documented at https://ssd-api.jpl.nasa.gov/doc/horizons.html.

## What this test establishes

The test checks that the app's Mars longitude remains within 60 arcseconds of three published Horizons values. This is an initial external reference check, not a complete planetary ephemeris validation. It does not validate the Moon, other planets, lunar nodes, ayanamsha, topocentric positions, ascendant, house cusps, or ancient/future epochs.

Horizons' apparent ecliptic-of-date convention differs from modern IAU 2000/2006 conventions. Do not tighten the tolerance or combine fixtures from different frames/time scales without a documented transformation.

## Next validation work

Add independent fixtures for the Moon and every supported planet, including multiple epochs, retrograde/stationary intervals, and dates near the supported time-range limits. Add separate reference suites for lunar nodes, ayanamsha, ascendant, and house cusps. Keep live Horizons retrieval out of ordinary unit tests; archive the response, complete query metadata, retrieval date, API signature, and provenance so CI remains deterministic.


## Live fixture capture utility

Use `tools/capture_jpl_horizons_fixture.py` to capture additional targets from the official API. The tool requests an Earth-geocentric observer ephemeris, TT epochs, and quantity 31 (apparent ecliptic longitude/latitude of date), and archives both parsed values and the raw Horizons response with its query parameters and retrieval timestamp. Example:

```sh
python tools/capture_jpl_horizons_fixture.py --target 499 --name Mars \
  --start 2016-10-25 --stop 2016-10-28 --step 1d \
  --output tests/fixtures/jpl_horizons_mars_capture.json
```

Run this only as an intentional maintainer action. Review the response and coordinate conventions before committing a fixture. Live network calls are not part of CI. The utility's parser and query construction are covered by offline unit tests. The current archived Mars fixture remains sourced from the published Swiss Ephemeris reproduction; the capture tool does not retroactively turn it into a fresh API capture.
