from core.forecast_engine import MONTHS


def test_forecast_month_names_cover_all_months_in_supported_core_languages():
    assert {"en", "bn", "hi"}.issubset(MONTHS)
    for language in ("en", "bn", "hi"):
        assert len(MONTHS[language]) == 12
        assert all(isinstance(name, str) and name.strip() for name in MONTHS[language])
