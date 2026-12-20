import os,tempfile,unittest
from core.report_export_bundle import write_export_bundle
class ExportBundleTests(unittest.TestCase):
 def test_bundle_written(self):
  with tempfile.TemporaryDirectory() as d:
   paths=write_export_bundle(d,{"report.pdf":b"%PDF","report.txt":"বাংলা".encode()})
   self.assertEqual(len(paths),2); self.assertEqual(open(os.path.join(d,"report.txt"),"rb").read(),"বাংলা".encode())
 def test_traversal_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(ValueError): write_export_bundle(d,{"../x":b"x"})
