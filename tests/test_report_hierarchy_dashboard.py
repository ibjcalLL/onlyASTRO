"""UI contract tests for report hierarchy and dashboard navigation."""
from pathlib import Path


def source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_language_selector_follows_reading_type_and_precedes_generate():
    text = source()
    reading = text.index("self.report_type_panel=BoxLayout")
    language = text.index('text="[b][color=F5D88B]REPORT LANGUAGE')
    generate = text.index('self.generate_btn=Button')
    assert reading < language < generate


def test_comparative_integrated_predictions_is_directly_selectable():
    text = source()
    assert '"Comparative Integrated Predictions"' in text
    assert 'elif reading_type == "Comparative Integrated Predictions":' in text
    assert 'section = special_comparison' in text
    assert 'reading_type in ("Integrated reading", "Astrology", "Comparative Integrated Predictions")' in text


def test_shared_brand_message_is_present_on_all_dashboard_pages():
    text = source()
    assert 'def _add_brand_intro(self, parent):' in text
    assert 'self._add_brand_intro(outer)' in text
    assert 'self._add_brand_intro(report_box)' in text
    assert 'self._add_brand_intro(history_box)' in text
    assert 'intro=self._make_card(home_box' in text


def test_reading_type_dropdown_has_room_for_all_choices():
    text = source()
    assert 'dropdown_height=dp(220)' in text
