"""Per-body acceptance policy for independently sourced Horizons reports."""
from math import isfinite

SUPPORTED_BODIES = (
    "Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter",
    "Saturn", "Uranus", "Neptune", "Pluto",
)


def summarize_horizons_acceptance(reports, *, tolerances_arcsec):
    """Validate body reports against explicit longitude/latitude tolerances."""
    if not isinstance(reports, (list, tuple)):
        raise TypeError("reports must be a list or tuple.")
    if not isinstance(tolerances_arcsec, dict) or set(tolerances_arcsec) != set(SUPPORTED_BODIES):
        raise ValueError("A tolerance pair is required for every supported body.")
    tolerances = {}
    for body in SUPPORTED_BODIES:
        pair = tolerances_arcsec[body]
        if not isinstance(pair, dict) or set(pair) != {"longitude", "latitude"}:
            raise ValueError(f"{body} needs longitude and latitude tolerances.")
        tolerances[body] = {}
        for axis in ("longitude", "latitude"):
            value = pair[axis]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("Tolerances must be numeric arcseconds.")
            value = float(value)
            if not isfinite(value) or value <= 0:
                raise ValueError("Tolerances must be finite and positive.")
            tolerances[body][axis] = value
    seen = set()
    results = {}
    for report in reports:
        if not isinstance(report, dict):
            raise TypeError("Each report must be a mapping.")
        body = report.get("body")
        if body not in SUPPORTED_BODIES or body in seen:
            raise ValueError("Report body is missing, unsupported or duplicated.")
        seen.add(body)
        epochs = report.get("results")
        if not isinstance(epochs, list) or not epochs:
            raise ValueError(f"{body} requires at least one epoch result.")
        checked = []
        for epoch in epochs:
            if not isinstance(epoch, dict):
                raise TypeError("Epoch result must be a mapping.")
            errors = {}
            for axis in ("longitude", "latitude"):
                value = epoch.get(axis + "_error_arcsec")
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    raise TypeError(f"{axis} error must be numeric.")
                value = float(value)
                if not isfinite(value) or value < 0:
                    raise ValueError(f"{axis} error must be finite and non-negative.")
                errors[axis] = value
            checked.append({
                "longitude_passed": errors["longitude"] <= tolerances[body]["longitude"],
                "latitude_passed": errors["latitude"] <= tolerances[body]["latitude"],
            })
        results[body] = {
            "epochs_checked": len(checked),
            "passed_epochs": sum(row["longitude_passed"] and row["latitude_passed"] for row in checked),
            "passed": all(row["longitude_passed"] and row["latitude_passed"] for row in checked),
            "tolerances_arcsec": tolerances[body],
        }
    return {
        "bodies_reported": sorted(seen),
        "missing_bodies": sorted(set(SUPPORTED_BODIES) - seen),
        "complete_coverage": seen == set(SUPPORTED_BODIES),
        "all_reported_passed": all(row["passed"] for row in results.values()),
        "per_body": results,
    }
