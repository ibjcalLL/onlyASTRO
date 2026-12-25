"""Canonical selection contract for the Report dashboard workflow."""

REPORT_TYPES = (
    "Overall Prediction",
    "Details Prediction",
    "Period Specific Forecast",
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
    if report_type == "Period Specific Forecast":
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


def resolve_generation_workflow(action, report_type=None, forecast_period=None,
                                kundali_sections=None, current_year=None):
    """Resolve a user action without allowing Report and Kundali state to leak.

    The Kundali route deliberately ignores report_type and forecast_period.
    It requires an explicit non-empty selection of supported Kundali sections.
    """
    if action == "kundali":
        allowed = {
            "rashi_d1", "navamsa_d9", "planetary_positions", "lagna",
            "nakshatra_pada", "vimshottari_dasha", "yogas", "bhava_analysis",
            "life_personality", "life_forecast", "marriage_relationship", "career_job",
            "finance", "health_wellness", "dasha_periods", "dosha_remedies",
        }
        selected = tuple(dict.fromkeys(
            item for item in (kundali_sections or ())
            if isinstance(item, str) and item in allowed
        ))
        if not selected:
            raise ValueError("Select at least one Kundali section.")
        return {
            "action": "kundali",
            "mode": "Detailed report",
            "reading_type": "Astrology",
            "forecast_scope": False,
            "forecast_year": None,
            "forecast_years": 0,
            "forecast_period": None,
            "kundali_sections": selected,
        }
    if action == "report":
        result = resolve_report_workflow(report_type, forecast_period, current_year)
        result["action"] = "report"
        result["kundali_sections"] = ()
        return result
    raise ValueError("Select either Report Generation or Kundali Generation.")
