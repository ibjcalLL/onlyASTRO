import pytest
from core.report_export_lifecycle import staged_output_path, remove_export


def test_failed_render_never_replaces_previous_export(tmp_path):
    destination = tmp_path / "forecast.pdf"
    destination.write_bytes(b"previous-valid-export")
    with pytest.raises(RuntimeError):
        with staged_output_path(destination) as staged:
            open(staged, "wb").write(b"partial")
            raise RuntimeError("simulated renderer failure")
    assert destination.read_bytes() == b"previous-valid-export"
    assert not list(tmp_path.glob(".jyotisangam-export-*"))


def test_export_deletion_is_idempotent(tmp_path):
    path = tmp_path / "forecast.pdf"
    path.write_bytes(b"pdf")
    assert remove_export(path) is True
    assert remove_export(path) is False
