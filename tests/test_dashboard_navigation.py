"""Regression checks for the consolidated JyotiSangam navigation."""
from pathlib import Path


def test_navigation_is_concise_and_domain_dashboards_are_merged():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    expected_tabs = (
        '("home","Home"),("insights","Insights"),("report","Reports"),'
        '("history","History"),("settings","Settings")'
    )
    assert expected_tabs in source
    assert '("astrology","Astrology")' not in source
    assert '("numerology","Numerology")' not in source
    assert '("palmistry","Palmistry")' not in source


def test_integrated_insights_keeps_all_three_domains_and_bilateral_palm_form():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert '_build_info_dashboard("insights","INTEGRATED INSIGHTS"' in source
    assert 'if name in ("palmistry", "insights"):' in source
    assert '("ASTROLOGY • INDIAN & INTERNATIONAL"' in source
    assert '("NUMEROLOGY • MULTI-METHOD"' in source
    assert '("PALMISTRY • LEFT + RIGHT HAND"' in source
    assert '("COMBINED SANGAM ANALYSIS"' in source


def test_forecast_and_remedy_engine_remains_wired_into_report_generation():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "from core.forecast_engine import build_future_forecast" in source
    assert "future = build_future_forecast(" in source
    assert "build_cross_system_remedies" in source
    assert '("PREMIUM REPORT EXPERIENCE"' in source
