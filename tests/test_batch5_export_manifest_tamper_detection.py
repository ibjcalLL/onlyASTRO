import tempfile
import unittest
from pathlib import Path
from core.report_manifest_verify import verify_manifest
import hashlib

class ExportManifestTamperDetectionTests(unittest.TestCase):
    def test_matching_digest_and_size_are_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"report.pdf"; data=b"%PDF-1.4 sample"; p.write_bytes(data)
            manifest={"sha256":hashlib.sha256(data).hexdigest(),"size_bytes":len(data)}
            self.assertTrue(verify_manifest(p,manifest)["ok"])
    def test_modified_artifact_is_detected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"report.pdf"; p.write_bytes(b"original")
            manifest={"sha256":hashlib.sha256(b"original").hexdigest(),"size_bytes":8}
            p.write_bytes(b"tampered")
            self.assertFalse(verify_manifest(p,manifest)["ok"])
    def test_missing_artifact_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            result=verify_manifest(Path(d)/"missing.pdf",{})
            self.assertFalse(result["ok"])
            self.assertIn("unavailable",result["reason"])

if __name__=="__main__": unittest.main()
