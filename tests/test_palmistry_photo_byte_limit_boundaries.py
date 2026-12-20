from PIL import Image
import pytest

from core.palmistry_engine import analyze_palm_photo


def test_photo_byte_limit_rejects_file_one_byte_over_limit(tmp_path):
    path = tmp_path / "palm.png"
    Image.new("RGB", (200, 200), (170, 130, 110)).save(path)
    size = path.stat().st_size
    with pytest.raises(ValueError, match="byte limit"):
        analyze_palm_photo(path, max_bytes=size - 1)


def test_photo_byte_limit_accepts_exact_file_size(tmp_path):
    path = tmp_path / "palm.png"
    Image.new("RGB", (200, 200), (170, 130, 110)).save(path)
    size = path.stat().st_size
    result = analyze_palm_photo(path, max_bytes=size)
    assert result["image_size"] == [200, 200]
