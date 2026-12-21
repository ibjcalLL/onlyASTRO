import unittest
from core.android_text_renderer import validate_bitmap_dimensions

class AndroidBitmapPixelBudgetTests(unittest.TestCase):
    def test_valid_page_dimensions_are_preserved(self):
        self.assertEqual(validate_bitmap_dimensions(1080,2400),(1080,2400))
    def test_excessive_pixel_budget_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"pixel budget"):
            validate_bitmap_dimensions(5000,5000)
    def test_excessive_single_dimension_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"maximum dimension"):
            validate_bitmap_dimensions(1000,12001)
    def test_boolean_dimensions_are_rejected(self):
        with self.assertRaises(TypeError): validate_bitmap_dimensions(True,100)

if __name__=="__main__": unittest.main()
