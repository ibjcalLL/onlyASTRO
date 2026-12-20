import pytest

from core.palmistry_engine import analyze_palm_photo


def test_missing_photo_path_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="unavailable"):
        analyze_palm_photo(tmp_path / "missing.png")


def test_corrupt_photo_is_rejected_with_safe_error(tmp_path):
    path = tmp_path / "corrupt.png"
    path.write_bytes(b"not an image")
    with pytest.raises(ValueError, match="Cannot analyse this image"):
        analyze_palm_photo(path)
