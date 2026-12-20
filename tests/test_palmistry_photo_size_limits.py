from PIL import Image
import pytest

from core.palmistry_engine import analyze_palm_photo


def test_photo_over_pixel_limit_is_rejected_before_analysis(tmp_path):
    path = tmp_path / "large.png"
    Image.new("RGB", (500, 500), (150, 120, 100)).save(path)
    with pytest.raises(ValueError, match="pixel limit"):
        analyze_palm_photo(path, max_pixels=100_000)


def test_photo_at_pixel_limit_is_allowed_to_continue_to_quality_checks(tmp_path):
    path = tmp_path / "at-limit.png"
    Image.new("RGB", (200, 200), (150, 120, 100)).save(path)
    result = analyze_palm_photo(path, max_pixels=40_000)
    assert result["image_size"] == [200, 200]
