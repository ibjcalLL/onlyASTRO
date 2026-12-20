from core.privacy_lifecycle import delete_exported_reports, list_exported_reports


def test_delete_only_removes_named_app_pdf_exports(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    owned = reports / "JyotiSangam_forecast.pdf"
    unrelated = reports / "notes.pdf"
    other = reports / "JyotiSangam_data.txt"
    owned.write_bytes(b"pdf")
    unrelated.write_bytes(b"keep")
    other.write_bytes(b"keep")
    assert len(list_exported_reports(tmp_path)) == 1
    assert delete_exported_reports(tmp_path) == 1
    assert not owned.exists()
    assert unrelated.exists() and other.exists()
