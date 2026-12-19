"""Tests for safe report markup conversion before Android TextView rendering."""
import unittest

from core.android_text_renderer import kivy_markup_to_html, split_markup_pages


class AndroidTextRendererMarkupTests(unittest.TestCase):
    def test_kivy_markup_is_converted_to_rendered_html_not_exposed_as_source(self):
        rendered = kivy_markup_to_html(
            "[b][color=F5D88B]रिपोर्ट[/color][/b]\n"
            "[font=JyotiBengali]বাংলা লেখা[/font] and English"
        )
        self.assertIn("<b>", rendered)
        self.assertIn('<font color="#F5D88B">रिपोर्ट</font>', rendered)
        self.assertIn("বাংলা লেখা", rendered)
        self.assertIn("<br/>", rendered)
        self.assertNotIn("[font=", rendered)
        self.assertNotIn("[color=", rendered)

    def test_long_reports_are_split_at_paragraph_boundaries(self):
        pages = split_markup_pages("a" * 10 + "\\n" + "b" * 10 + "\\n" + "c" * 10, max_chars=12)
        self.assertEqual(pages, ["a" * 10, "b" * 10, "c" * 10])

    def test_untrusted_html_characters_are_escaped(self):
        rendered = kivy_markup_to_html("Name <script>alert(1)</script> & text")
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertIn("&amp; text", rendered)


if __name__ == "__main__":
    unittest.main()
