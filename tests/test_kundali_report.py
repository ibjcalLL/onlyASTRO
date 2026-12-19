from core.kundali_report import build_kundali_report


def sample_chart():
    return {
        "julian_day": 2460000.5,
        "ayanamsa": 24.1,
        "ascendant": 15.0,
        "positions": {
            "Sun": 10.0, "Moon": 45.0, "Mars": 80.0,
            "Mercury": 12.0, "Jupiter": 130.0, "Venus": 200.0,
            "Saturn": 280.0,
        },
        "systems": {
            "Vedic (Sidereal)": {"moon_sign": "Taurus", "nakshatra": "Rohini", "pada": 2},
            "Vedic Navamsa (D9)": {"planetary_signs": {"Sun": "Aries", "Moon": "Cancer"}},
            "Vimshottari Dasha": {
                "sequence": ["Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu", "Venus", "Sun"],
                "balance_years": 4.5,
            },
        },
    }


def test_kundali_report_contains_all_eight_sections_and_nine_planets():
    report = build_kundali_report(sample_chart(), "1990-01-02")
    for heading in (
        "1. RASHI CHART (D1)", "2. NAVAMSA CHART (D9)",
        "3. PLANETARY POSITIONS", "4. LAGNA / ASCENDANT",
        "5. NAKSHATRA & PADA", "6. VIMSHOTTARI DASHA",
        "7. IMPORTANT YOGA INDICATIONS", "8. BHAVA ANALYSIS",
    ):
        assert heading in report
    for planet in ("Sun", "Moon", "Mars", "Mercury", "Jupiter",
                   "Venus", "Saturn", "Rahu", "Ketu"):
        assert planet in report
    assert "Antardasha" in report
    assert "House 12" in report


def test_kundali_report_discloses_approximation_and_method_limits():
    report = build_kundali_report(sample_chart(), "1990-01-02")
    assert "approximate planetary model" in report
    assert "mean Rahu/Ketu" in report
    assert "limited yoga checks" in report


def test_kundali_dashboard_is_separate_and_launches_astrology_report():
    from pathlib import Path
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert '("kundali","Kundali")' in source
    assert "def _build_kundali_dashboard(self):" in source
    assert "def _launch_kundali_report(self, *_):" in source
    assert 'section = build_kundali_report(chart, data.get("date", ""), code)' in source
