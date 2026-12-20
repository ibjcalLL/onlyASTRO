import pytest
from datetime import date, datetime

from core.comparative_readings import calculate_numerology


def test_numerology_accepts_iso_dates_and_date_objects():
    text_result = calculate_numerology("Ada Lovelace", "1815-12-10", "2026-12-21")
    date_result = calculate_numerology("Ada Lovelace", date(1815, 12, 10), date(2026, 12, 21))
    assert text_result == date_result


@pytest.mark.parametrize("bad_name", [None, 42, [], object()])
def test_numerology_rejects_non_text_names(bad_name):
    with pytest.raises(TypeError, match="name must be text"):
        calculate_numerology(bad_name, "2000-01-01")


def test_numerology_rejects_oversized_name():
    with pytest.raises(ValueError, match="256 characters"):
        calculate_numerology("A" * 257, "2000-01-01")


@pytest.mark.parametrize("bad_date", ["01-02-2000", "2000-02-30", "", 20000101, None])
def test_numerology_rejects_invalid_birth_dates(bad_date):
    with pytest.raises((TypeError, ValueError)):
        calculate_numerology("Ada", bad_date)


@pytest.mark.parametrize("bad_reference", ["2026/12/21", "2026-13-01", datetime(2026, 12, 21)])
def test_numerology_rejects_invalid_reference_dates(bad_reference):
    with pytest.raises((TypeError, ValueError)):
        calculate_numerology("Ada", "2000-01-01", bad_reference)
