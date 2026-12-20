import tempfile
import unittest
from pathlib import Path

from PIL import Image

from core.palmistry_engine import analyze_palm_photo


class PalmPhotoSafetyAuditTests(unittest.TestCase):
    def test_photo_analysis_enforces_byte_and_pixel_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "palm.png"
            Image.new("RGB", (400, 500), (180, 140, 120)).save(path)
            with self.assertRaisesRegex(ValueError, "byte limit"):
                analyze_palm_photo(path, max_bytes=10)
            with self.assertRaisesRegex(ValueError, "pixel limit"):
                analyze_palm_photo(path, max_pixels=1000)

    def test_photo_analysis_rejects_boolean_or_invalid_limits(self):
        with self.assertRaisesRegex(ValueError, "max_bytes"):
            analyze_palm_photo("missing.png", max_bytes=True)
        with self.assertRaisesRegex(ValueError, "max_pixels"):
            analyze_palm_photo("missing.png", max_pixels=False)

    def test_photo_analysis_reports_no_storage_and_no_named_line_recognition(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "palm.png"
            Image.new("RGB", (400, 500), (180, 140, 120)).save(path)
            result = analyze_palm_photo(path)
            self.assertEqual(result["photo_storage"], "not_performed_by_analysis_function")
            self.assertIn("no named palm-line recognition", result["recognition_scope"])


if __name__ == "__main__":
    unittest.main()
