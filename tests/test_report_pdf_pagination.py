import unittest
from core.report_pdf_pagination import paginate_text, validate_pages

class ReportPdfPaginationTests(unittest.TestCase):
    def test_long_unicode_text_is_lossless_and_bounded(self):
        source = ("বাংলা report paragraph. " * 500) + "\n" + ("हिन्दी विवरण " * 300)
        pages = paginate_text(source, 240)
        self.assertTrue(validate_pages(pages, 240))
        self.assertEqual("".join(pages), source)
    def test_invalid_page_budget_is_rejected(self):
        with self.assertRaises(ValueError):
            paginate_text("report", 0)
