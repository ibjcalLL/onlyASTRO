import os
import tempfile
import unittest

from core.android_report_delivery import save_to_downloads, share_report_text


class AndroidReportDeliveryTests(unittest.TestCase):
    def test_download_rejects_missing_source_and_invalid_metadata(self):
        with self.assertRaises(ValueError):
            save_to_downloads("/missing/report.txt", "report.txt", "text/plain")
        with tempfile.NamedTemporaryFile() as source:
            with self.assertRaises(ValueError):
                save_to_downloads(source.name, "", "text/plain")
            with self.assertRaises(ValueError):
                save_to_downloads(source.name, "report.txt", "invalid")

    def test_share_rejects_empty_report(self):
        with self.assertRaises(ValueError):
            share_report_text("")
        with self.assertRaises(ValueError):
            share_report_text(None)


if __name__ == "__main__":
    unittest.main()
