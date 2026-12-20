import pytest
from core.report_export import validate_pdf_artifact


def test_pdf_preflight_accepts_valid_container_and_reports_review_gates(tmp_path):
    path = tmp_path / "report.pdf"
    path.write_bytes(b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF\n")
    result = validate_pdf_artifact(path)
    assert result["valid_container"] is True
    assert result["size_bytes"] == path.stat().st_size
    assert result["visual_review_required"] is True
    assert result["text_extraction_review_required"] is True


@pytest.mark.parametrize("payload", [b"", b"not a pdf", b"%PDF-1.4\nmissing eof"])
def test_pdf_preflight_rejects_incomplete_artifacts(tmp_path, payload):
    path = tmp_path / "bad.pdf"
    path.write_bytes(payload)
    with pytest.raises(ValueError):
        validate_pdf_artifact(path)
