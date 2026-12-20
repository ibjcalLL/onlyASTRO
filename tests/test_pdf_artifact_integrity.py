import tempfile
import unittest
from pathlib import Path

from core.report_export import export_pdf, validate_pdf_artifact


class PdfArtifactIntegrityTests(unittest.TestCase):
    def test_exported_pdf_has_valid_header_and_eof_marker(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "jyotisangam-report.pdf"
            export_pdf(
                "JyotiSangam personal report\nStrong points\nWeak points\nProblems to watch",
                {"Language": "English", "Report": "Smoke test"},
                path,
                "en",
            )
            result = validate_pdf_artifact(path)
            self.assertTrue(result["valid_container"])
            self.assertGreater(result["size_bytes"], 100)
            self.assertTrue(result["visual_review_required"])

    def test_preflight_rejects_missing_or_non_pdf_file(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.pdf"
            with self.assertRaisesRegex(ValueError, "does not exist"):
                validate_pdf_artifact(missing)
            invalid = Path(directory) / "invalid.pdf"
            invalid.write_bytes(b"not a pdf file")
            with self.assertRaisesRegex(ValueError, "too small"):
                validate_pdf_artifact(invalid)
            invalid.write_bytes(b"not a pdf file with enough bytes")
            with self.assertRaisesRegex(ValueError, "signature"):
                validate_pdf_artifact(invalid)

    def test_preflight_rejects_truncated_pdf(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "truncated.pdf"
            path.write_bytes(b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\n")
            with self.assertRaisesRegex(ValueError, "end-of-file"):
                validate_pdf_artifact(path)


if __name__ == "__main__":
    unittest.main()
