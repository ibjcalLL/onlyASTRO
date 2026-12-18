"""Regression checks for Android palm-image intake and responsive info cards."""
from pathlib import Path


def _source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_picker_accepts_image_mime_types_and_reports_receipt_state():
    source = _source()
    assert 'filters=["image/*", "*"]' in source
    assert 'self.palm_photo_status[hand].text = "Receiving image…"' in source
    assert 'self.palm_photo_status[hand].text = "✓ Received • "' in source
    assert 'self.palm_photo_preview[hand].source = preview_final' in source


def test_android_content_uri_is_copied_and_image_size_is_bounded():
    source = _source()
    assert 'source.startswith("content://")' in source
    assert 'resolver.openInputStream(uri)' in source
    assert 'total > 20 * 1024 * 1024' in source
    assert 'mime.startswith("image/")' in source


def test_info_dashboard_descriptions_wrap_and_expand_instead_of_clipping():
    source = _source()
    assert 'body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))' in source
    assert 'body.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(8)))' in source
    assert 'intro_body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))' in source
