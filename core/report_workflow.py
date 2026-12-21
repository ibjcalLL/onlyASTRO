"""Canonical selection contract for the Report dashboard workflow."""

REPORT_TYPES = (
    "Overall Prediction",
    "Details Prediction",
    "Forecast Period Specific",
    "Astrology",
    "Numerology",
    "Palmistry",
    "Integrated Forecast Reading",
    "Comparative Integrated Prediction",
    "Traditional Remedies & Guidance",
)

FORECAST_PERIODS = (
    "Yearly Prediction - Current Year",
    "Monthly Prediction - Current Year",
    "Advanced Forecast - Next 5 Years - Yearly Only",
    "Advanced Forecast - Next 5 Years (60 Months) - Monthly",
)


def resolve_report_workflow(report_type, forecast_period=None, current_year=None):
    """Return the calculation contract for one visible report selection."""
    from datetime import datetime

    year = int(current_year if current_year is not None else datetime.now().year)
    if report_type not in REPORT_TYPES:
        raise ValueError("Select a valid report type.")
    if report_type == "Forecast Period Specific":
        periods = {
            FORECAST_PERIODS[0]: (1, "yearly"),
            FORECAST_PERIODS[1]: (1, "monthly"),
            FORECAST_PERIODS[2]: (5, "yearly"),
            FORECAST_PERIODS[3]: (5, "monthly"),
        }
        if forecast_period not in periods:
            raise ValueError("Select a forecast period.")
        years, kind = periods[forecast_period]
        return {
            "mode": "Detailed report",
            "reading_type": "Integrated reading",
            "forecast_scope": True,
            "forecast_year": year,
            "forecast_years": years,
            "forecast_period": kind,
        }

    reading_types = {
        "Astrology": "Astrology",
        "Numerology": "Numerology",
        "Palmistry": "Palmistry",
        "Integrated Forecast Reading": "Integrated reading",
        "Comparative Integrated Prediction": "Comparative Integrated Predictions",
        "Traditional Remedies & Guidance": "Traditional Remedies & Guidance",
    }
    return {
        "mode": "Overall prediction" if report_type == "Overall Prediction" else "Detailed report",
        "reading_type": reading_types.get(report_type, "Integrated reading"),
        "forecast_scope": False,
        "forecast_year": year,
        "forecast_years": 1,
        "forecast_period": "yearly",
    }
