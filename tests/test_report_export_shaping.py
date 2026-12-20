"""Tests for Indic-aware PDF export routing."""
import unittest
from pathlib import Path
from unittest.mock import patch

from core.report_export import export_pdf, plain_report


class ShapedPdfExportTests(unittest.TestCase):
    def test_android_shaped_renderer_is_preferred_when_available(self):
        output_path = str(Path(__file__).resolve().with_name("shaped-test.pdf"))
        with patch("core.report_export._export_android_shaped_pdf", return_value=True) as render:
            result = export_pdf("বাংলা যুক্তাক্ষর ও संस्कृतम्", {"language": "bn"}, output_path, "bn")
        self.assertEqual(result, output_path)
        render.assert_called_once_with(
            "বাংলা যুক্তাক্ষর ও संस्कृतम्", {"language": "bn"}, output_path, "bn"
        )

    def test_plain_report_preserves_normalized_native_script_text(self):
        value = plain_report("[b]বাংলা[/b] — [i]कि[/i]")
        self.assertEqual(value, "বাংলা — कि")

    def test_export_pdf_rejects_invalid_public_input_types(self):
        from core.report_export import export_pdf
        with self.assertRaises(TypeError):
            export_pdf(None, {}, "out.pdf")
        with self.assertRaises(TypeError):
            export_pdf("report", [], "out.pdf")
        with self.assertRaises(ValueError):
            export_pdf("report", {}, "")
        with self.assertRaises(ValueError):
            export_pdf("report", {}, "out.pdf", language="")


if __name__ == "__main__":
    unittest.main()
