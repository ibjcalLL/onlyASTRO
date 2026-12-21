import os
import tempfile
import unittest
import zipfile
import xml.etree.ElementTree as ET

from core.report_export import export_docx, export_txt


class TextAndDocxExportTests(unittest.TestCase):
    def test_txt_export_preserves_unicode_and_removes_kivy_markup(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "report.txt")
            export_txt(
                "[b]বাংলা প্রতিবেদন[/b]\\nजीवन पथ अंक: 7\\nYear: 2027",
                {"name": "A&B", "language": "bn"},
                path,
                "bn",
            )
            with open(path, encoding="utf-8") as stream:
                result = stream.read()
            self.assertIn("বাংলা প্রতিবেদন", result)
            self.assertIn("जीवन पथ अंक: 7", result)
            self.assertIn("A&B", result)
            self.assertNotIn("[b]", result)

    def test_docx_is_valid_open_xml_package_with_bengali_and_hindi_text(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "report.docx")
            export_docx(
                "[b]বাংলা প্রতিবেদন[/b]\\nहिंदी रिपोर्ट: 2027",
                {"name": "Test"},
                path,
                "hi",
            )
            self.assertTrue(zipfile.is_zipfile(path))
            with zipfile.ZipFile(path) as archive:
                self.assertIn("[Content_Types].xml", archive.namelist())
                self.assertIn("_rels/.rels", archive.namelist())
                xml = archive.read("word/document.xml")
            root = ET.fromstring(xml)
            text = "".join(node.text or "" for node in root.iter()
                           if node.tag.endswith("}t"))
            self.assertIn("বাংলা প্রতিবেদন", text)
            self.assertIn("हिंदी रिपोर्ट: 2027", text)

    def test_failed_export_does_not_replace_existing_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "report.txt")
            with open(path, "w", encoding="utf-8") as stream:
                stream.write("previous")
            with self.assertRaises(TypeError):
                export_txt(None, {}, path, "en")
            with open(path, encoding="utf-8") as stream:
                self.assertEqual(stream.read(), "previous")

    def test_invalid_export_arguments_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "report.docx")
            with self.assertRaises(TypeError):
                export_docx(123, {}, path, "en")
            with self.assertRaises(ValueError):
                export_docx("report", {}, "", "en")


if __name__ == "__main__":
    unittest.main()
