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

 def test_invalid_late_entry_does_not_publish_earlier_valid_file(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(TypeError):
    write_export_bundle(d,{"report.txt":b"valid","manifest.json":"not-bytes"})
   self.assertFalse(os.path.exists(os.path.join(d,"report.txt")))
 def test_invalid_late_filename_does_not_publish_earlier_valid_file(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(ValueError):
    write_export_bundle(d,{"report.txt":b"valid","../escape":b"bad"})
   self.assertFalse(os.path.exists(os.path.join(d,"report.txt")))
