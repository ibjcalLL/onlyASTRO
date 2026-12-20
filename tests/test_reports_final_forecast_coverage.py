from core.forecast_engine import build_future_forecast


def test_two_year_forecast_has_complete_monthly_coverage():
    chart = {"ascendant": 100.0, "strength_rows": [
        {"planet": "Jupiter", "sign": "Cancer", "house": 9, "score": 2}
    ]}
    report = build_future_forecast(
        chart, "1990-01-01", numerology=None, palms={}, remedies=[],
        start_year=2027, years=2,
    )
    assert "Year 2027" in report and "Year 2028" in report
    assert "January 2027" in report and "December 2028" in report
    assert report.count("Personal month:") == 24
    assert "timing" in report.lower()
    assert "not" in report.lower()
