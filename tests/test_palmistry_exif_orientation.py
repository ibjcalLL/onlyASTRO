from PIL import Image

from core.palmistry_engine import analyze_palm_photo


def test_photo_analysis_applies_exif_orientation_before_dimensions(tmp_path):
    path = tmp_path / "rotated.jpg"
    image = Image.new("RGB", (400, 200), (180, 140, 120))
    exif = image.getexif()
    exif[274] = 6  # EXIF orientation: rotate 90 degrees clockwise.
    image.save(path, exif=exif)
    result = analyze_palm_photo(path)
    assert result["image_size"] == [200, 400]
