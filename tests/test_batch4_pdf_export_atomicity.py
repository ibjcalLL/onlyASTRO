import tempfile
import unittest
from pathlib import Path
from core.report_export_bundle import atomic_write_bytes, write_export_bundle

class PDFExportAtomicityTests(unittest.TestCase):
    def test_atomic_write_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"report.pdf"; atomic_write_bytes(p,b"PDF")
            self.assertEqual(p.read_bytes(),b"PDF")
    def test_bundle_rejects_path_traversal_name(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): write_export_bundle(d,{"../escape.pdf":b"x"})
    def test_bundle_validates_all_members_before_writing(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(TypeError):
                write_export_bundle(d,{"valid.pdf":b"x","bad.pdf":object()})
            self.assertFalse((Path(d)/"valid.pdf").exists())

if __name__=="__main__": unittest.main()
