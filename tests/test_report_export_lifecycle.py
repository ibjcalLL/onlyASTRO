import pytest

from core.report_export_lifecycle import remove_export, staged_output_path


def test_staged_output_publishes_only_after_success(tmp_path):
    destination = tmp_path / "final.pdf"
    with staged_output_path(destination) as staged:
        with open(staged, "wb") as stream:
            stream.write(b"%PDF-1.4\n%%EOF")
        assert not destination.exists()
    assert destination.read_bytes() == b"%PDF-1.4\n%%EOF"


def test_staged_output_failure_preserves_previous_destination(tmp_path):
    destination = tmp_path / "final.pdf"
    destination.write_bytes(b"previous")
    with pytest.raises(RuntimeError):
        with staged_output_path(destination) as staged:
            with open(staged, "wb") as stream:
                stream.write(b"partial")
            raise RuntimeError("render failed")
    assert destination.read_bytes() == b"previous"
    assert not list(tmp_path.glob(".jyotisangam-export-*"))


def test_staged_output_rejects_empty_artifact(tmp_path):
    destination = tmp_path / "empty.pdf"
    with pytest.raises(ValueError, match="missing or empty"):
        with staged_output_path(destination):
            pass
    assert not destination.exists()


def test_remove_export_is_idempotent(tmp_path):
    path = tmp_path / "report.pdf"
    path.write_bytes(b"pdf")
    assert remove_export(path) is True
    assert remove_export(path) is False
