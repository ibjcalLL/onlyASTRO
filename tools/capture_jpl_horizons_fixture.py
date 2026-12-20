#!/usr/bin/env python3
"""Capture reproducible geocentric apparent ecliptic coordinates from JPL Horizons.

This is an explicit maintainer tool; normal tests never make network requests.
Example:
  python tools/capture_jpl_horizons_fixture.py --target 499 --name Mars \
      --start 2016-10-25 --stop 2016-10-28 --step 1d \
      --output tests/fixtures/jpl_horizons_mars_capture.json
"""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.parse
import urllib.request


ENDPOINT = "https://ssd.jpl.nasa.gov/api/horizons.api"


def build_parameters(target, start, stop, step):
    return {
        "format": "json",
        "COMMAND": "'" + str(target) + "'",
        "OBJ_DATA": "NO",
        "MAKE_EPHEM": "YES",
        "EPHEM_TYPE": "OBSERVER",
        "CENTER": "500@399",
        "START_TIME": "'" + start + "'",
        "STOP_TIME": "'" + stop + "'",
        "STEP_SIZE": "'" + step + "'",
        "TIME_TYPE": "TT",
        "QUANTITIES": "'31'",
        "ANG_FORMAT": "DEG",
        "EXTRA_PREC": "YES",
        "CSV_FORMAT": "YES",
        "CAL_FORMAT": "JD",
    }


def parse_horizons_result(result_text):
    """Parse $$SOE/$$EOE CSV rows; quantity 31 longitude/latitude are last."""
    if not isinstance(result_text, str):
        raise TypeError("Horizons result must be text.")
    if "$$SOE" not in result_text or "$$EOE" not in result_text:
        raise ValueError("Horizons response has no complete $$SOE/$$EOE data block.")
    block = result_text.split("$$SOE", 1)[1].split("$$EOE", 1)[0]
    values = []
    for row in csv.reader(line for line in block.splitlines() if line.strip()):
        if len(row) < 3:
            continue
        try:
            jd = float(row[0].strip())
            longitude = float(row[-2].strip())
            latitude = float(row[-1].strip())
        except (ValueError, IndexError):
            continue
        if not all(map(lambda x: x == x and abs(x) != float("inf"),
                       (jd, longitude, latitude))):
            raise ValueError("Horizons returned a non-finite numeric value.")
        if not 0.0 <= longitude < 360.0 or not -90.0 <= latitude <= 90.0:
            raise ValueError("Horizons returned coordinates outside valid ranges.")
        values.append({
            "julian_day_tt": jd,
            "longitude_deg": longitude,
            "latitude_deg": latitude,
        })
    if not values:
        raise ValueError("No numeric Horizons quantity-31 rows could be parsed.")
    return values


def capture_fixture(target, name, start, stop, step, timeout=45):
    params = build_parameters(target, start, stop, step)
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url, headers={"User-Agent": "JyotiSangam-ephemeris-fixture-capture/1.0"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if payload.get("error"):
        raise RuntimeError("JPL Horizons API error: " + str(payload["error"]))
    signature = payload.get("signature")
    if not isinstance(signature, dict) or not signature.get("version"):
        raise RuntimeError("JPL Horizons response is missing its versioned API signature.")
    result_text = payload.get("result")
    if not result_text:
        raise RuntimeError("JPL Horizons response did not contain result data.")
    return {
        "source": "NASA/JPL Horizons API",
        "api_endpoint": ENDPOINT,
        "api_signature": signature,
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "target": name,
        "target_id": str(target),
        "centre": "Earth geocentre (500@399)",
        "ephemeris_type": "OBSERVER",
        "time_scale": "TT",
        "coordinates": (
            "apparent geocentric ecliptic longitude/latitude of date; "
            "Horizons quantity 31; IAU 1976/1980 convention"
        ),
        "quantity": 31,
        "api_parameters": params,
        "values": parse_horizons_result(result_text),
        "raw_response_text": result_text,
        "provenance_note": (
            "Captured live from the official JPL Horizons API. Preserve the "
            "raw response and retrieval timestamp; re-capture may differ when "
            "JPL updates Earth-orientation or ephemeris data."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, help="Horizons target ID, e.g. 499")
    parser.add_argument("--name", required=True, help="Human-readable target name")
    parser.add_argument("--start", required=True, help="Start calendar date")
    parser.add_argument("--stop", required=True, help="Stop calendar date (exclusive)")
    parser.add_argument("--step", default="1d", help="Horizons step size, default 1d")
    parser.add_argument("--output", required=True, help="Output JSON fixture path")
    args = parser.parse_args()
    fixture = capture_fixture(args.target, args.name, args.start, args.stop, args.step)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(fixture, indent=2) + "\n", encoding="utf-8")
    print("Wrote", len(fixture["values"]), "Horizons epochs to", output)


if __name__ == "__main__":
    main()
