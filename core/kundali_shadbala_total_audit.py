"""Independent completeness and arithmetic audit for six-part Shadbala totals."""
import math

COMPONENTS = ("sthana", "dig", "kala", "cheshta", "naisargika", "drik")


def audit_shadbala_totals(planets, *, tolerance=1e-6):
    if not isinstance(planets, dict) or not planets:
        raise ValueError("planets must be a non-empty mapping")
    if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)) or not math.isfinite(float(tolerance)) or tolerance < 0:
        raise ValueError("tolerance must be finite and non-negative")
    rows = {}
    for planet, values in planets.items():
        if not isinstance(values, dict):
            raise TypeError(f"{planet} components must be a mapping")
        missing = [name for name in COMPONENTS if name not in values]
        invalid = [
            name for name in COMPONENTS
            if name in values and (
                isinstance(values[name], bool)
                or not isinstance(values[name], (int, float))
                or not math.isfinite(float(values[name]))
            )
        ]
        if missing or invalid:
            rows[planet] = {"status": "incomplete", "missing": missing, "invalid": invalid}
            continue
        expected = sum(float(values[name]) for name in COMPONENTS)
        supplied = values.get("total")
        if supplied is not None and (
            isinstance(supplied, bool)
            or not isinstance(supplied, (int, float))
            or not math.isfinite(float(supplied))
        ):
            rows[planet] = {"status": "invalid_total", "expected_total": expected}
            continue
        difference = None if supplied is None else abs(expected - float(supplied))
        rows[planet] = {
            "status": "valid" if difference is None or difference <= tolerance else "total_mismatch",
            "expected_total": expected,
            "supplied_total": supplied,
            "absolute_difference": difference,
        }
    return {
        "status": "complete" if all(row["status"] == "valid" for row in rows.values()) else "issues_found",
        "component_names": COMPONENTS,
        "planets": rows,
    }
