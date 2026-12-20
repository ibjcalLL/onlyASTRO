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


def test_kundali_report_can_include_only_selected_sections():
    report = build_kundali_report(
        sample_chart(), "1990-01-02",
        selected_sections=["lagna", "marriage_relationship"],
    )
    assert "LAGNA / ASCENDANT" in report
    assert "MARRIAGE & RELATIONSHIP REPORT" in report
    assert "RASHI CHART (D1)" not in report
    assert "NAVAMSA CHART (D9)" not in report
    assert "CAREER / JOB PREDICTION" not in report


def test_kundali_report_rejects_empty_or_unknown_section_selection():
    import pytest
    with pytest.raises(ValueError, match="at least one"):
        build_kundali_report(sample_chart(), "1990-01-02", selected_sections=[])
    with pytest.raises(ValueError, match="Unknown Kundali section"):
        build_kundali_report(sample_chart(), "1990-01-02", selected_sections=["not_a_section"])


def test_kundali_dashboard_exposes_selectable_sections_and_passes_selection():
    from pathlib import Path
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert '("kundali","Kundali")' in source
    assert "def _build_kundali_dashboard(self):" in source
    assert "self.kundali_section_checks = {}" in source
    assert "def _selected_kundali_sections(self):" in source
    assert "selected_sections=data.get(\"kundali_sections\")" in source
