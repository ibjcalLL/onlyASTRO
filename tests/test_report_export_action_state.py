"""Report export controls are unavailable until report text exists."""
from pathlib import Path


def test_copy_and_pdf_controls_start_disabled():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'self.copy_report_button=Button(text="Copy text"' in source
    assert 'self.pdf_export_button=Button(text="PDF (optional)"' in source
    assert "disabled=True" in source[source.index('self.copy_report_button=Button'):source.index('history_button=Button')]
    assert 'self.txt_export_button=Button(text="Download TXT"' in source
    assert 'self.docx_export_button=Button(text="Download DOCX"' in source
    assert 'self.share_report_button=Button(text="Share report"' in source


def test_copy_and_pdf_controls_enable_after_nonempty_report_is_displayed():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    method = source.split("def _show_report", 1)[1].split("def format_report", 1)[0]
    assert "self.copy_report_button.disabled = not bool(str(text).strip())" in method
    assert "self.pdf_export_button.disabled = not has_report" in method
    assert "self.txt_export_button.disabled = not has_report" in method
    assert "self.docx_export_button.disabled = not has_report" in method
    assert "self.share_report_button.disabled = not has_report" in method


def test_download_and_share_actions_are_connected_to_real_handlers():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'self.txt_export_button.bind(on_press=lambda *_:self.export_report("txt"))' in source
    assert 'self.docx_export_button.bind(on_press=lambda *_:self.export_report("docx"))' in source
    assert "self.share_report_button.bind(on_press=self.share_report)" in source
    export_method = source.split("def export_report", 1)[1].split("def share_report", 1)[0]
    assert '"txt": (export_txt, "text/plain; charset=utf-8")' in export_method
    assert '"docx": (export_docx,' in export_method
    assert "save_to_downloads(path, filename, mime_type)" in export_method


def test_share_action_uses_android_system_share_sheet():
    source = (Path(__file__).resolve().parents[1] / "core" / "android_report_delivery.py").read_text(encoding="utf-8")
    assert "intent_class.ACTION_SEND" in source
    assert "intent_class.EXTRA_TEXT" in source
    assert "intent_class.createChooser(intent, chooser_title)" in source
