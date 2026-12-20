from core.forecast_engine import MONTHS


def test_forecast_month_names_have_complete_localized_month_sets():
    assert set(MONTHS) >= {"en", "bn", "hi"}
    for language in ("en", "bn", "hi"):
        assert len(MONTHS[language]) == 12
        assert all(isinstance(month, str) and month.strip() for month in MONTHS[language])
