"""Runtime contract tests for independent Report and Kundali generation."""
import pytest

from core.report_workflow import (
    FORECAST_PERIODS,
    REPORT_TYPES,
    resolve_generation_workflow,
    resolve_report_workflow,
)


def test_all_report_types_resolve_to_report_action():
    for report_type in REPORT_TYPES:
        kwargs = {"forecast_period": FORECAST_PERIODS[0]} if report_type == "Forecast Period Specific" else {}
        result = resolve_generation_workflow("report", report_type=report_type, current_year=2026, **kwargs)
        assert result["action"] == "report"
        assert result["kundali_sections"] == ()
        assert result["forecast_year"] == 2026


@pytest.mark.parametrize(
    ("period", "years", "kind"),
    [
        (FORECAST_PERIODS[0], 1, "yearly"),
        (FORECAST_PERIODS[1], 1, "monthly"),
        (FORECAST_PERIODS[2], 5, "yearly"),
        (FORECAST_PERIODS[3], 5, "monthly"),
    ],
)
def test_forecast_periods_resolve_to_expected_horizon(period, years, kind):
    result = resolve_report_workflow("Forecast Period Specific", period, current_year=2026)
    assert (result["forecast_years"], result["forecast_period"]) == (years, kind)
    assert result["forecast_scope"] is True


def test_kundali_action_ignores_report_and_forecast_selections():
    sections = ("rashi_d1", "navamsa_d9", "vimshottari_dasha")
    result = resolve_generation_workflow(
        "kundali",
        report_type="Forecast Period Specific",
        forecast_period=FORECAST_PERIODS[-1],
        kundali_sections=sections,
        current_year=2026,
    )
    assert result["action"] == "kundali"
    assert result["kundali_sections"] == sections
    assert result["forecast_scope"] is False
    assert result["forecast_year"] is None
    assert result["forecast_years"] == 0
    assert result["forecast_period"] is None


def test_kundali_sections_are_filtered_and_deduplicated():
    result = resolve_generation_workflow(
        "kundali",
        kundali_sections=("rashi_d1", "unknown", "rashi_d1", None, "lagna"),
    )
    assert result["kundali_sections"] == ("rashi_d1", "lagna")


def test_empty_or_invalid_kundali_selection_is_rejected():
    with pytest.raises(ValueError, match="Select at least one Kundali section"):
        resolve_generation_workflow("kundali", kundali_sections=("unknown", None))


def test_invalid_report_or_action_is_rejected():
    with pytest.raises(ValueError, match="valid report type"):
        resolve_report_workflow("Not a report")
    with pytest.raises(ValueError, match="either Report Generation or Kundali Generation"):
        resolve_generation_workflow("other")
