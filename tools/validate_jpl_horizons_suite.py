#!/usr/bin/env python3
"""Validate a directory of archived, provenance-preserving JPL Horizons fixtures."""
import argparse
import json
from pathlib import Path

from core.jpl_horizons_validation import (
    compare_horizons_fixture,
    load_horizons_fixture,
)


def validate_fixture_directory(directory, *, tolerance_arcsec=60.0):
    """Validate every JSON fixture in a directory and return an aggregate report."""
    root = Path(directory)
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    paths = sorted(root.glob("jpl_horizons_*.json"))
    if not paths:
        raise ValueError("No jpl_horizons_*.json fixtures found in " + str(root))
    reports = []
    for path in paths:
        fixture = load_horizons_fixture(path)
        report = compare_horizons_fixture(
            fixture, tolerance_arcsec=tolerance_arcsec
        )
        report["fixture"] = path.name
        reports.append(report)
    return {
        "fixture_count": len(reports),
        "epochs_checked": sum(item["epochs_checked"] for item in reports),
        "passed": all(item["passed"] for item in reports),
        "fixtures": reports,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture-dir", required=True)
    parser.add_argument("--tolerance-arcsec", type=float, default=60.0)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    report = validate_fixture_directory(
        args.fixture_dir, tolerance_arcsec=args.tolerance_arcsec
    )
    output = Path(args.report)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "fixture_count": report["fixture_count"],
        "epochs_checked": report["epochs_checked"],
        "passed": report["passed"],
        "report": str(output),
    }, indent=2))
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
