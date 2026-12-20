"""Tests for app-private PDF export deletion and data lifecycle boundaries."""
from pathlib import Path

import pytest

from core.privacy_lifecycle import (\n    delete_exported_reports, delete_palm_photo_files, list_exported_reports,\n)


def test_lists_only_generated_pdfs_in_private_reports_folder(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    target = reports / "JyotiSangam_User_20261220_120000.pdf"
    target.write_bytes(b"pdf")
    (reports / "other.pdf").write_bytes(b"keep")
    (reports / "JyotiSangam_notes.txt").write_text("keep", encoding="utf-8")
    (tmp_path / "JyotiSangam_external.pdf").write_bytes(b"keep")

    assert list_exported_reports(tmp_path) == (target,)


def test_delete_removes_only_app_generated_pdf_exports(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    target = reports / "JyotiSangam_User_20261220_120000.pdf"
    target.write_bytes(b"pdf")
    unrelated = reports / "other.pdf"
    unrelated.write_bytes(b"keep")
    subdir = reports / "archive"
    subdir.mkdir()
    (subdir / "JyotiSangam_old.pdf").write_bytes(b"keep")

    assert delete_exported_reports(tmp_path) == 1
    assert not target.exists()
    assert unrelated.read_bytes() == b"keep"
    assert (subdir / "JyotiSangam_old.pdf").is_file()


def test_missing_reports_directory_is_empty_and_safe(tmp_path):
    assert list_exported_reports(tmp_path) == ()
    assert delete_exported_reports(tmp_path) == 0


def test_symlinked_reports_directory_is_rejected(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "JyotiSangam_secret.pdf").write_bytes(b"keep")
    (tmp_path / "reports").symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match="symbolic link"):
        delete_exported_reports(tmp_path)
    assert (outside / "JyotiSangam_secret.pdf").is_file()


def test_privacy_controls_and_disclosure_match_storage_behaviour():
    root = Path(__file__).resolve().parents[1]
    app = (root / "main.py").read_text(encoding="utf-8")
    spec = (root / "buildozer.spec").read_text(encoding="utf-8")
    assert "delete_exported_reports" in app
    assert "Delete app-private PDF exports" in app
    assert "copies you save or share elsewhere" in app.lower()
    assert "Open-Meteo" in app
    assert "connectivity-check" in app
    assert "android.permissions = INTERNET, ACCESS_NETWORK_STATE" in spec
    assert "ACCESS_FINE_LOCATION" not in spec
    assert "ACCESS_COARSE_LOCATION" not in spec


def test_birth_details_are_session_scoped_and_only_language_preference_is_persisted():
    root = Path(__file__).resolve().parents[1]
    app = (root / "main.py").read_text(encoding="utf-8")
    assert 'self.config.set("preferences", "report_language", language)' in app
    assert "self.report_history = []" in app
    assert "def _delete_exported_reports(self):" in app
    assert "folder = os.path.join(self.user_data_dir, \"reports\")" in app
    assert "self.last_report_metadata" in app



def test_disabling_palm_photos_deletes_only_app_copied_originals_and_previews(tmp_path):
    folder = tmp_path / "palm_photos"
    folder.mkdir()
    left = folder / "left_palm.jpg"
    preview = folder / "left_palm.jpg.preview.jpg"
    right = folder / "right_palm.png"
    unrelated = folder / "notes.txt"
    for path in (left, preview, right, unrelated):
        path.write_bytes(b"data")

    assert delete_palm_photo_files(tmp_path, "left") == 2
    assert not left.exists()
    assert not preview.exists()
    assert right.is_file()
    assert unrelated.is_file()
    assert delete_palm_photo_files(tmp_path) == 1
    assert not right.exists()
    assert unrelated.is_file()


def test_palm_photo_deletion_rejects_symlinked_private_directory(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "left_palm.jpg").write_bytes(b"keep")
    (tmp_path / "palm_photos").symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match="symbolic link"):
        delete_palm_photo_files(tmp_path)
    assert (outside / "left_palm.jpg").is_file()


def test_disabling_optional_photo_attachment_invokes_private_file_deletion():
    root = Path(__file__).resolve().parents[1]
    app = (root / "main.py").read_text(encoding="utf-8")
    toggle = app.split("def _toggle_palm_photos", 1)[1].split("def select_palm_photo", 1)[0]
    assert "delete_palm_photo_files(self.user_data_dir)" in toggle
    assert "if not active:" in toggle
