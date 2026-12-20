import tempfile
from pathlib import Path

from PIL import Image

from core.palmistry_engine import analyze_palm_photo


def test_photo_diagnostics_require_human_review_and_do_not_claim_model_inference(tmp_path):
    path = tmp_path / "palm.png"
    Image.new("RGB", (400, 500), (180, 140, 120)).save(path)
    result = analyze_palm_photo(path)
    assert result["human_review_required"] is True
    assert result["model_inference_performed"] is False
    assert "no named palm-line recognition" in result["recognition_scope"]
