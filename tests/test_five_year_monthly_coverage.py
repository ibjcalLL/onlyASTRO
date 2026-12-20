import pytest

import core.forecast_engine as forecast


def _fixed_transit_snapshot(year, month, ascendant):
    return {"Jupiter": 2, "Saturn": 10, "Mars": 7}


def test_five_year_structured_forecast_has_all_sixty_months(monkeypatch):
    monkeypatch.setattr(forecast, "_transit_snapshot", _fixed_transit_snapshot)
    monkeypatch.setattr(forecast, "calculate_transit_events", lambda start, end: [])
    result = forecast.build_monthly_forecast_data(
        {"ascendant": 12.0}, "1990-05-12", start_year=2027, years=5
    )
    assert result["expected_months"] == 60
    assert result["actual_months"] == 60
    assert result["coverage_complete"] is True
    assert [(row["year"], row["month"]) for row in result["months"]] == [
        (year, month) for year in range(2027, 2032) for month in range(1, 13)
    ]
    assert all(set(row["scores"]) == {
        "career", "marriage", "business", "money", "study", "travel"
    } for row in result["months"])


def test_monthly_forecast_rejects_duplicate_or_invalid_duration_types():
    with pytest.raises(TypeError, match="integer"):
        forecast.build_monthly_forecast_data({"ascendant": 0}, "1990-01-01", 2027, True)
    with pytest.raises(ValueError, match="between 1 and 10"):
        forecast.build_monthly_forecast_data({"ascendant": 0}, "1990-01-01", 2027, 0)


def test_monthly_forecast_rejects_year_window_past_datetime_limit():
    with pytest.raises(ValueError, match="end by year 9999"):
        forecast.build_monthly_forecast_data({"ascendant": 0}, "1990-01-01", 9998, 5)


def test_monthly_forecast_rejects_invalid_birth_date_and_ascendant():
    with pytest.raises(ValueError, match="ISO date"):
        forecast.build_monthly_forecast_data({"ascendant": 0}, "01-01-1990", 2027, 5)
    with pytest.raises(ValueError, match="finite"):
        forecast.build_monthly_forecast_data({"ascendant": float("nan")}, "1990-01-01", 2027, 5)
