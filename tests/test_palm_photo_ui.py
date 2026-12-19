"""Regression checks for Android palm-image intake and responsive info cards."""
from pathlib import Path


def _source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_android_picker_uses_storage_access_framework_and_image_mime_type():
    source = _source()
    assert "Intent.ACTION_OPEN_DOCUMENT" in source
    assert "Intent.CATEGORY_OPENABLE" in source
    assert 'intent.setType("image/*")' in source
    assert "Intent.FLAG_GRANT_READ_URI_PERMISSION" in source
    assert "Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION" in source
    assert 'PythonActivity.mActivity.startActivityForResult(intent, 0x4A53)' in source
    assert "def _on_android_photo_result" in source


def test_android_content_uri_is_copied_and_image_size_is_bounded_consistently():
    source = _source()
    assert 'source.startswith("content://")' in source
    assert "resolver.openInputStream(uri)" in source
    assert "total > 20 * 1024 * 1024" in source
    assert "os.path.getsize(photo_path) <= 20 * 1024 * 1024" in source
    assert 'mime.startswith("image/")' in source


def test_photo_upload_remains_optional_until_user_enables_it():
    source = _source()
    assert "self.palm_photo_enabled = False" in source
    assert 'self.palm_photo_checkbox = CheckBox(active=False' in source
    assert 'for hand in (("left", "right") if self.palm_photo_enabled else ())' in source


def test_info_dashboard_descriptions_wrap_and_expand_instead_of_clipping():
    source = _source()
    assert 'body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))' in source
    assert 'body.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(8)))' in source
    assert 'intro_body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))' in source
