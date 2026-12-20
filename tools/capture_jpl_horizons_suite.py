#!/usr/bin/env python3
"""Capture a reproducible multi-body JPL Horizons reference suite.

Example:
  python tools/capture_jpl_horizons_suite.py --start 2020-01-01 \
      --stop 2020-01-03 --step 1d --output-dir tests/fixtures/jpl_horizons
This is a maintainer-only live-network operation; CI uses archived fixtures.
"""
import argparse
import json
from pathlib import Path

from tools.capture_jpl_horizons_fixture import capture_fixture


# Horizons SPK IDs for the geocentric apparent observer-ephemeris targets.
SUPPORTED_TARGETS = {
    "Sun": "10",
    "Moon": "301",
    "Mercury": "199",
    "Venus": "299",
    "Mars": "499",
    "Jupiter": "599",
    "Saturn": "699",
    "Uranus": "799",
    "Neptune": "899",
    "Pluto": "999",
}


def capture_suite(start, stop, step, output_dir, bodies=None):
    """Capture each requested body to its own provenance-preserving JSON file."""
    selected = list(SUPPORTED_TARGETS) if bodies is None else list(bodies)
    unknown = sorted(set(selected) - set(SUPPORTED_TARGETS))
    if unknown:
        raise ValueError("Unsupported Horizons body name(s): " + ", ".join(unknown))
    if not selected:
        raise ValueError("At least one body must be selected.")

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    outputs = []
    for name in selected:
        fixture = capture_fixture(
            SUPPORTED_TARGETS[name], name, start, stop, step
        )
        path = destination / ("jpl_horizons_" + name.lower() + ".json")
        path.write_text(
            json.dumps(fixture, indent=2, sort_keys=True) + "\\n",
            encoding="utf-8",
        )
        outputs.append(path)
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, help="Start calendar date")
    parser.add_argument("--stop", required=True, help="Stop calendar date (exclusive)")
    parser.add_argument("--step", default="1d", help="Horizons step size, default 1d")
    parser.add_argument("--output-dir", required=True, help="Directory for JSON fixtures")
    parser.add_argument(
        "--bodies", nargs="+", choices=sorted(SUPPORTED_TARGETS),
        help="Optional subset; defaults to Sun, Moon and all supported planets",
    )
    args = parser.parse_args()
    outputs = capture_suite(
        args.start, args.stop, args.step, args.output_dir, args.bodies
    )
    print("Wrote", len(outputs), "JPL Horizons body fixtures.")


if __name__ == "__main__":
    main()
