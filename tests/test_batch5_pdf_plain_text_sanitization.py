import unittest
from core.report_export import plain_report

class PDFPlainTextSanitizationTests(unittest.TestCase):
    def test_kivy_markup_is_removed(self):
        self.assertEqual(plain_report("[b]Bold[/b] and [i]italic[/i]"),"Bold and italic")
    def test_color_markup_is_removed(self):
        self.assertEqual(plain_report("[color=ff0000]red[/color]"),"red")
    def test_escaped_brackets_are_restored(self):
        self.assertEqual(plain_report("value &bl; 2 &br;"),"value [ 2 ]")
    def test_unicode_is_normalized(self):
        self.assertEqual(plain_report("e\u0301"),"é")

if __name__=="__main__": unittest.main()
