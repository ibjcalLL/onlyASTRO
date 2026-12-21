"""Integrity validation for generated Vimshottari period timelines."""
from datetime import datetime, timezone

DASHA_LORDS = ("Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury")


def _instant(value, field):
    if not isinstance(value, datetime):
        raise TypeError(f"{field} must be a datetime")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")
    return value.astimezone(timezone.utc)


def validate_dasha_periods(periods, *, require_contiguous=True):
    """Validate [{lord,start,end}] periods and return a normalized audit."""
    if not isinstance(periods, (list, tuple)) or not periods:
        raise ValueError("periods must be a non-empty list or tuple")
    normalized = []
    for index, period in enumerate(periods):
        if not isinstance(period, dict):
            raise TypeError(f"periods[{index}] must be a mapping")
        lord = period.get("lord")
        if lord not in DASHA_LORDS:
            raise ValueError(f"periods[{index}] has an unknown Vimshottari lord")
        start = _instant(period.get("start"), f"periods[{index}].start")
        end = _instant(period.get("end"), f"periods[{index}].end")
        if end <= start:
            raise ValueError(f"periods[{index}] must have positive duration")
        if normalized:
            previous_end = normalized[-1]["end"]
            if start < previous_end:
                raise ValueError(f"periods[{index}] overlaps the previous period")
            if require_contiguous and start != previous_end:
                raise ValueError(f"periods[{index}] leaves a gap after the previous period")
        normalized.append({"lord": lord, "start": start, "end": end})
    return {
        "status": "valid",
        "period_count": len(normalized),
        "start": normalized[0]["start"],
        "end": normalized[-1]["end"],
        "periods": normalized,
        "contiguous": all(
            normalized[i]["end"] == normalized[i + 1]["start"]
            for i in range(len(normalized) - 1)
        ),
    }
