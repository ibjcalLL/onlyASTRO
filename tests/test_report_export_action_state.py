"""Report export controls are unavailable until report text exists."""
from pathlib import Path


def test_copy_and_pdf_controls_start_disabled():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'self.copy_report_button=Button(text="Copy text"' in source
    assert 'self.pdf_export_button=Button(text="PDF (optional)"' in source
    assert "disabled=True" in source[source.index('self.copy_report_button=Button'):source.index('history_button=Button')]


def test_copy_and_pdf_controls_enable_after_nonempty_report_is_displayed():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    method = source.split("def _show_report", 1)[1].split("def format_report", 1)[0]
    assert "self.copy_report_button.disabled = not bool(str(text).strip())" in method
    assert "self.pdf_export_button.disabled = not bool(str(text).strip())" in method
