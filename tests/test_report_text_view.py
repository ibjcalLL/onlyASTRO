"""Regression checks for the readable in-app report presentation."""
from pathlib import Path


def _source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_report_screen_is_a_markup_enabled_normal_text_view():
    source = _source()
    assert 'REPORT • NORMAL TEXT VIEW' in source
    assert 'self.output=Label(' in source
    assert 'markup=True' in source
    display = source.split('    def _display_report_text(', 1)[1].split('    def _show_report(', 1)[0]
    assert 'self.output.text = text' in display
    assert 'self.output.markup = True' in display
    assert 'render_android_text_bitmap(' in display
    assert 'split_markup_pages(text)' in display


def test_report_generation_does_not_create_xml_as_the_default_view():
    source = _source()
    show_report = source.split('    def _show_report(', 1)[1].split('    def format_report(', 1)[0]
    assert 'export_xml(' not in show_report
    assert 'self._display_report_text(text, language_code=lang)' in show_report
    assert 'Normal Text View' in show_report


def test_optional_export_does_not_replace_the_normal_text_view():
    source = _source()
    assert 'PDF export unavailable; normal Text View remains displayed:' in source
    assert 'export_pdf(self.report_text, self.last_report_metadata' in source
    assert 'XML view is removed' in source
    assert 'Clipboard.copy(plain_report(self.report_text))' in source


def test_footer_renders_script_font_markup_instead_of_showing_raw_tags():
    source = _source()
    assert 'self.footer_message_native = False' in source
    assert 'render_indic_script_diacritic_aligned_bitmap(' in source
    assert 'self.footer_messages[0], footer_path' in source
    assert 'Label(text=self.footer_messages[0]' in source
    assert 'markup=False' in source
