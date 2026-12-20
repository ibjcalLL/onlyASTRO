"""Tests for Indic-aware PDF export routing."""
import unittest
from unittest.mock import patch

from core.report_export import export_pdf, plain_report


class ShapedPdfExportTests(unittest.TestCase):
    def test_android_shaped_renderer_is_preferred_when_available(self):
        with patch("core.report_export._export_android_shaped_pdf", return_value=True) as render:
            result = export_pdf("বাংলা যুক্তাক্ষর ও संस्कृतम्", {"language": "bn"}, "/tmp/shaped.pdf", "bn")
        self.assertEqual(result, "/tmp/shaped.pdf")
        render.assert_called_once_with(
            "বাংলা যুক্তাক্ষর ও संस्कृतम्", {"language": "bn"}, "/tmp/shaped.pdf", "bn"
        )

    def test_plain_report_preserves_normalized_native_script_text(self):
        value = plain_report("[b]বাংলা[/b] — [i]कि[/i]")
        self.assertEqual(value, "বাংলা — कि")


if __name__ == "__main__":
    unittest.main()
