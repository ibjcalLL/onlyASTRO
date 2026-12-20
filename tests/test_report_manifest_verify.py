import hashlib,tempfile,unittest
from pathlib import Path
from core.report_manifest_verify import verify_manifest
class ManifestVerifyTests(unittest.TestCase):
 def test_hash_and_size(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"x.pdf"; data=b"%PDF-1.4\n%%EOF"; p.write_bytes(data)
   self.assertTrue(verify_manifest(p,{"sha256":hashlib.sha256(data).hexdigest(),"size_bytes":len(data)})["ok"])
 def test_tamper_detected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"x"; p.write_bytes(b"changed")
   self.assertFalse(verify_manifest(p,{"sha256":"0"*64,"size_bytes":1})["ok"])
