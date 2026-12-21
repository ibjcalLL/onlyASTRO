import tempfile
import unittest
from pathlib import Path
from core.privacy_lifecycle import list_exported_reports, delete_exported_reports

class PrivateReportExportLifecycleTests(unittest.TestCase):
    def test_listing_and_deletion_only_target_app_generated_pdfs(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/"reports"; folder.mkdir()
            (folder/"JyotiSangam_one.pdf").write_bytes(b"pdf")
            (folder/"other.pdf").write_bytes(b"keep")
            (folder/"JyotiSangam_notes.txt").write_text("keep")
            self.assertEqual(len(list_exported_reports(d)),1)
            self.assertEqual(delete_exported_reports(d),1)
            self.assertTrue((folder/"other.pdf").exists())
            self.assertTrue((folder/"JyotiSangam_notes.txt").exists())
    def test_symlinked_reports_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as outside:
            link=Path(d)/"reports"; link.symlink_to(outside,target_is_directory=True)
            with self.assertRaises(ValueError): list_exported_reports(d)

if __name__=="__main__": unittest.main()
