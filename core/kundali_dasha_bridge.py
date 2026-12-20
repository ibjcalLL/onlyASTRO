"""Adapter from chart Moon longitude to the dated Vimshottari engine."""
from datetime import datetime, timezone
from core.dasha_engine import calculate_vimshottari_timeline

def kundali_dasha_timeline(chart, birth_utc, reference_date=None, mahadasha_count=18):
    if not isinstance(chart, dict):
        raise ValueError("Kundali chart must be a mapping.")
    systems = chart.get("systems")
    sidereal = systems.get("Vedic (Sidereal)") if isinstance(systems, dict) else None
    positions = sidereal.get("positions") if isinstance(sidereal, dict) else None
    moon = positions.get("Moon") if isinstance(positions, dict) else None
    if moon is None:
        moon = chart.get("positions", {}).get("Moon") if isinstance(chart.get("positions"), dict) else None
    if isinstance(moon, bool) or not isinstance(moon, (int, float)):
        raise ValueError("Kundali chart requires a numeric sidereal Moon longitude.")
    try:
        return calculate_vimshottari_timeline(moon, birth_utc, reference_date, mahadasha_count)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Unable to build Kundali Dasha timeline: {exc}") from exc
