"""Validation helpers for complete, ordered monthly forecast payloads."""
from datetime import date

def validate_month_keys(month_keys, start_year, years):
    if not isinstance(start_year, int) or isinstance(start_year, bool):
        raise TypeError("start_year must be an integer")
    if not isinstance(years, int) or isinstance(years, bool) or not 1 <= years <= 10:
        raise ValueError("years must be an integer from 1 to 10")
    expected = [f"{year:04d}-{month:02d}" for year in range(start_year, start_year + years) for month in range(1, 13)]
    supplied = list(month_keys)
    if supplied != expected:
        missing = [key for key in expected if key not in supplied]
        duplicates = sorted({key for key in supplied if supplied.count(key) > 1})
        unexpected = [key for key in supplied if key not in expected]
        raise ValueError(f"monthly forecast coverage mismatch: missing={missing}, duplicates={duplicates}, unexpected={unexpected}")
    return tuple(expected)

def month_key(value):
    if isinstance(value, date):
        return value.strftime("%Y-%m")
    if isinstance(value, str) and len(value) == 7 and value[4] == "-":
        try:
            year, month = map(int, value.split("-"))
            date(year, month, 1)
        except (TypeError, ValueError):
            raise ValueError("month must use a valid YYYY-MM value")
        return value
    raise ValueError("month must be a date or YYYY-MM string")
