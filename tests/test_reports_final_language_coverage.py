from core.forecast_engine import build_future_forecast


def test_forecast_localization_keeps_native_script_content():
    chart = {"ascendant": 100.0, "strength_rows": [
        {"planet": "Jupiter", "sign": "Cancer", "house": 9, "score": 2}
    ]}
    expected = {
        "en": "STRONG POINTS",
        "bn": "শক্তিশালী দিক",
        "hi": "मजबूत पक्ष",
    }
    for language, heading in expected.items():
        report = build_future_forecast(
            chart, "1990-01-01", numerology=None, palms={}, remedies=[],
            lang=language, start_year=2027, years=1,
        )
        assert heading in report
        assert "2027" in report
        assert "Personal month:" not in report or language == "en"
