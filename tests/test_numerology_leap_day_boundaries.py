import pytest
from datetime import date

from core.comparative_readings import calculate_numerology


def test_leap_day_birth_date_is_valid_and_preserved():
    result = calculate_numerology("Ada", date(2000, 2, 29), date(2028, 2, 29))
    assert result["Pythagorean Extended"]["birthday_number"] == 11
    assert result["Pythagorean Extended"]["reference_date"] == "2028-02-29"


def test_non_leap_year_february_29_is_rejected():
    with pytest.raises(ValueError):
        calculate_numerology("Ada", "2001-02-29", "2026-12-21")
