import tempfile
import unittest
from pathlib import Path

from PIL import Image

from core.image_security import (
    ALLOWED_IMAGE_FORMATS,
    MAX_IMAGE_BYTES,
    create_safe_image_preview,
)


class SafePalmImageImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "source.png"
        self.preview = self.root / "preview.jpg"

    def tearDown(self):
        self.temp.cleanup()

    def test_accepts_png_and_writes_jpeg_preview(self):
        Image.new("RGB", (32, 24), "white").save(self.source, format="PNG")
        result = create_safe_image_preview(self.source, self.preview)
        self.assertEqual(result, str(self.preview))
        with Image.open(self.preview) as image:
            self.assertEqual(image.format, "JPEG")
            self.assertEqual(image.size, (32, 24))

    def test_rejects_non_image_content_even_with_image_extension(self):
        self.source.write_bytes(b"MZ this is not an image")
        with self.assertRaisesRegex(ValueError, "not a safe, valid image"):
            create_safe_image_preview(self.source, self.preview)

    def test_rejects_svg_and_other_unapproved_formats(self):
        self.source.write_text("<svg xmlns='http://www.w3.org/2000/svg'/>")
        with self.assertRaisesRegex(ValueError, "JPEG, PNG or WebP"):
            create_safe_image_preview(self.source, self.preview)

    def test_rejects_empty_and_oversized_files(self):
        self.source.write_bytes(b"")
        with self.assertRaises(ValueError):
            create_safe_image_preview(self.source, self.preview)
        self.source.write_bytes(b"x" * (MAX_IMAGE_BYTES + 1))
        with self.assertRaises(ValueError):
            create_safe_image_preview(self.source, self.preview)

    def test_rejects_symlink_sources(self):
        target = self.root / "target.png"
        Image.new("RGB", (2, 2)).save(target)
        link = self.root / "link.png"
        link.symlink_to(target)
        with self.assertRaisesRegex(ValueError, "regular file"):
            create_safe_image_preview(link, self.preview)

    def test_rejects_oversized_decoded_dimensions(self):
        # A tiny compressed image can still declare a dangerous pixel count.
        from unittest.mock import patch

        Image.new("RGB", (2, 2)).save(self.source)
        class Oversized:
            format = "PNG"
            n_frames = 1
            size = (100_000, 100_000)
            def verify(self): pass
            def close(self): pass
            def __enter__(self): return self
            def __exit__(self, *args): self.close()

        with patch("core.image_security.Image.open", return_value=Oversized()):
            with self.assertRaisesRegex(ValueError, "dimensions are too large"):
                create_safe_image_preview(self.source, self.preview)


if __name__ == "__main__":
    unittest.main()
