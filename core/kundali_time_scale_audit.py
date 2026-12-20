"""Validation helpers for Julian-day time-scale conversion audits."""
import math


def assert_julian_day(value, name="Julian day"):
    """Validate and normalize an astronomical Julian day value."""
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 1_000_000
    ):
        raise ValueError(f"{name} must be a finite astronomical Julian day")
    return float(value)


def validate_round_trip(original, restored, tolerance_seconds=2.0):
    """Measure a Julian-day round-trip error against a seconds tolerance."""
    original_jd = assert_julian_day(original, "Original Julian day")
    restored_jd = assert_julian_day(restored, "Restored Julian day")

    if (
        isinstance(tolerance_seconds, bool)
        or not isinstance(tolerance_seconds, (int, float))
        or not math.isfinite(tolerance_seconds)
        or tolerance_seconds < 0
    ):
        raise ValueError("tolerance_seconds must be non-negative and finite")

    error_seconds = abs(original_jd - restored_jd) * 86_400.0
    return {
        "ok": error_seconds <= tolerance_seconds,
        "error_seconds": error_seconds,
        "tolerance_seconds": float(tolerance_seconds),
    }
