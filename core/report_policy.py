"""Input requirements for each JyotiSangam report type."""

FIELD_LABELS = {
    "name": "Name",
    "date": "Date of birth (YYYY-MM-DD)",
    "time": "Time of birth (HH:MM or HH:MM:SS)",
    "place": "Place of birth",
}

def required_report_fields(report_mode, reading_type):
    """Return fields truly needed for the selected report.

    Numerology can run from name/date alone. Palmistry can run from manual
    observations alone. Astrology-based modes need complete birth details.
    """
    if report_mode == "Overall prediction":
        return ("name", "date", "time", "place")
    if reading_type == "Numerology":
        return ("name", "date")
    if reading_type == "Palmistry":
        return ()
    return ("name", "date", "time", "place")

def missing_report_fields(data, report_mode, reading_type):
    """Return human-readable missing required fields in stable order."""
    return [
        FIELD_LABELS[key]
        for key in required_report_fields(report_mode, reading_type)
        if not str((data or {}).get(key, "") or "").strip()
    ]
