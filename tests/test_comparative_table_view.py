"""Regression tests for the mobile-readable comparative report tables."""
from core.special_comparative_report import HEADINGS, _table


def test_comparative_table_uses_bordered_rows_instead_of_raw_markdown():
    labels = HEADINGS["en"]
    rendered = _table(
        [
            ("Vedic Astrology", {"Moon": "Taurus", "Nakshatra": "Rohini"},
             "Sidereal chart indicators"),
            ("Numerology", {"Life Path": 6}, "Birth-date calculation"),
        ],
        labels,
        "en",
    )

    assert "┌" in rendered and "└" in rendered
    assert "│ Method: Vedic Astrology" in rendered
    assert "Calculated result / evidence" in rendered
    assert "Moon: Taurus" in rendered
    assert "Interpretive note: Sidereal chart indicators" in rendered
    assert "COMPARISON 2" in rendered
    assert "--- | --- | ---" not in rendered


def test_empty_comparative_table_shows_explicit_no_data_row():
    rendered = _table([], HEADINGS["en"], "en")

    assert "COMPARISON 1" in rendered
    assert "No usable input is available." in rendered
