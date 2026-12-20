"""Date-based Vimshottari Mahadasha and Antardasha timeline.

Traditional proportional durations use the 120-year Vimshottari cycle.
Calendar conversion uses 365.2425 days per dasha year; published software and
lineages can differ in year-length convention, so this convention is explicit.
"""
from datetime import date, datetime, timedelta, timezone

DASHA_LORDS = ("Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury")
DASHA_YEARS = {
    "Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
    "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17,
}
NAKSHATRA_SPAN = 360.0 / 27.0
DASHA_CYCLE_YEARS = 120.0
DAYS_PER_DASHA_YEAR = 365.2425


def _as_utc(value):
    if isinstance(value, date) and not isinstance(value, datetime):
        value = datetime(value.year, value.month, value.day, tzinfo=timezone.utc)
    if not isinstance(value, datetime):
        raise TypeError("Date-time value must be a datetime or date.")
    if value.tzinfo is None:
        raise ValueError("Date-time must include a timezone; pass the birth time as UTC.")
    return value.astimezone(timezone.utc)


def _add_dasha_years(moment, years):
    return moment + timedelta(days=float(years) * DAYS_PER_DASHA_YEAR)


def nakshatra_index(longitude):
    """Return a zero-based Nakshatra index with stable exact-boundary handling.

    Decimal representations of n * (360/27) can divide to n-epsilon.
    Snap only machine-scale representation noise (1e-12 of a Nakshatra);
    genuine values just before a boundary remain in the previous Nakshatra.
    """
    value = float(longitude)
    if not 0.0 <= value < 360.0:
        raise ValueError("Moon sidereal longitude must be in [0, 360).")
    ratio = value / NAKSHATRA_SPAN
    nearest = round(ratio)
    if abs(ratio - nearest) <= 1e-12:
        return min(26, int(nearest))
    return min(26, int(ratio))


def _sequence_from(lord):
    index = DASHA_LORDS.index(lord)
    return DASHA_LORDS[index:] + DASHA_LORDS[:index]


def calculate_vimshottari_timeline(moon_sidereal_longitude, birth_utc,
                                   reference_date=None, mahadasha_count=18):
    """Return dated Maha/Antardasha periods and the period active at reference_date.

    The first Mahadasha begins before birth by the elapsed fraction of its full
    duration. Its remaining balance therefore ends at the correctly calculated
    date after birth. Antardasha proportions are computed within each full
    Mahadasha, including the birth-time subperiod.
    """
    longitude = float(moon_sidereal_longitude)
    if not 0.0 <= longitude < 360.0:
        raise ValueError("Moon sidereal longitude must be in [0, 360).")
    birth = _as_utc(birth_utc)
    reference = _as_utc(reference_date or datetime.now(timezone.utc))
    if not 1 <= int(mahadasha_count) <= 36:
        raise ValueError("Mahadasha count must be between 1 and 36.")

    nak_index = nakshatra_index(longitude)
    within_nak = longitude - nak_index * NAKSHATRA_SPAN
    progress = within_nak / NAKSHATRA_SPAN
    first_lord = DASHA_LORDS[nak_index % 9]
    first_years = DASHA_YEARS[first_lord]
    first_balance = first_years * (1.0 - progress)
    first_start = _add_dasha_years(birth, -first_years * progress)

    sequence = _sequence_from(first_lord)
    periods = []
    cursor = first_start
    current_maha = None
    current_antar = None
    for index in range(int(mahadasha_count)):
        lord = sequence[index % 9]
        duration = DASHA_YEARS[lord]
        end = _add_dasha_years(cursor, duration)
        antar_periods = []
        antar_cursor = cursor
        for sub_lord in _sequence_from(lord):
            sub_years = duration * DASHA_YEARS[sub_lord] / DASHA_CYCLE_YEARS
            antar_end = _add_dasha_years(antar_cursor, sub_years)
            item = {
                "lord": sub_lord,
                "start_utc": antar_cursor.isoformat(),
                "end_utc": antar_end.isoformat(),
                "duration_years": round(sub_years, 8),
            }
            antar_periods.append(item)
            if antar_cursor <= reference < antar_end:
                current_antar = {"mahadasha_lord": lord, **item}
            antar_cursor = antar_end
        period = {
            "lord": lord,
            "start_utc": cursor.isoformat(),
            "end_utc": end.isoformat(),
            "duration_years": duration,
            "antardashas": antar_periods,
        }
        periods.append(period)
        if cursor <= reference < end:
            current_maha = period
        cursor = end

    return {
        "system": "Vimshottari Dasha",
        "year_length_days": DAYS_PER_DASHA_YEAR,
        "nakshatra_index_1_based": nak_index + 1,
        "nakshatra_progress": round(progress, 10),
        "birth_mahadasha": first_lord,
        "birth_balance_years": round(first_balance, 8),
        "mahadashas": periods,
        "active_mahadasha": (
            {k: current_maha[k] for k in ("lord", "start_utc", "end_utc")}
            if current_maha else None
        ),
        "active_antardasha": current_antar,
        "reference_utc": reference.isoformat(),
        "limitations": [
            "Traditional timing convention; not scientifically validated prediction.",
            "Dasha-year conversion uses 365.2425 days; alternate lineage conventions can shift boundary dates.",
            "Birth-time accuracy and the selected ayanamsa affect Moon nakshatra and period boundaries.",
        ],
    }
