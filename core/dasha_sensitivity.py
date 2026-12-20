"""Compare Dasha results from independently recalculated birth-time samples."""
from datetime import datetime, timezone
from core.dasha_engine import calculate_vimshottari_timeline


def compare_birth_time_sensitivity(samples):
    """Compare labelled samples, each with its own UTC birth time and Moon longitude.

    Moon longitude must be independently calculated for every candidate time
    using the same ephemeris and ayanamsa. This function does not extrapolate it.
    """
    if isinstance(samples, (str, bytes)):
        raise TypeError("Birth-time samples must be an iterable of mappings.")
    try:
        items = tuple(samples)
    except TypeError as exc:
        raise TypeError("Birth-time samples must be an iterable of mappings.") from exc
    if len(items) < 2:
        raise ValueError("At least two birth-time samples are required.")

    results = []
    seen_labels = set()
    for sample in items:
        if not hasattr(sample, "get"):
            raise TypeError("Each birth-time sample must be a mapping.")
        label = sample.get("label")
        if not isinstance(label, str) or not label.strip():
            raise ValueError("Each birth-time sample needs a non-empty label.")
        if label in seen_labels:
            raise ValueError("Birth-time sample labels must be unique.")
        seen_labels.add(label)
        birth_utc = sample.get("birth_utc")
        if not isinstance(birth_utc, datetime):
            raise TypeError("Each sample birth_utc must be a datetime.")
        longitude = sample.get("moon_sidereal_longitude")
        timeline = calculate_vimshottari_timeline(
            longitude, birth_utc, birth_utc, mahadasha_count=1
        )
        first = timeline["mahadashas"][0]
        results.append({
            "label": label,
            "birth_utc": birth_utc.astimezone(timezone.utc).isoformat(),
            "moon_sidereal_longitude": float(longitude),
            "nakshatra_index_1_based": timeline["nakshatra_index_1_based"],
            "nakshatra_progress": timeline["nakshatra_progress"],
            "birth_mahadasha": timeline["birth_mahadasha"],
            "birth_balance_years": timeline["birth_balance_years"],
            "first_mahadasha_end_utc": first["end_utc"],
        })

    baseline = results[0]
    comparisons = []
    for result in results[1:]:
        comparisons.append({
            "from_label": baseline["label"],
            "to_label": result["label"],
            "nakshatra_changed": baseline["nakshatra_index_1_based"] != result["nakshatra_index_1_based"],
            "birth_mahadasha_changed": baseline["birth_mahadasha"] != result["birth_mahadasha"],
            "birth_balance_change_years": round(result["birth_balance_years"] - baseline["birth_balance_years"], 8),
            "first_mahadasha_end_shift_days": round((
                datetime.fromisoformat(result["first_mahadasha_end_utc"])
                - datetime.fromisoformat(baseline["first_mahadasha_end_utc"])
            ).total_seconds() / 86400, 6),
        })

    return {
        "method": "independently recalculated Moon longitude per birth-time sample",
        "baseline_label": baseline["label"],
        "samples": results,
        "comparisons_to_baseline": comparisons,
        "limitations": [
            "Results depend on the accuracy of each supplied birth time and Moon longitude.",
            "All samples must use the same ephemeris, ayanamsa and UTC conversion conventions.",
            "This is a sensitivity comparison, not evidence that any candidate birth time is correct.",
        ],
    }
