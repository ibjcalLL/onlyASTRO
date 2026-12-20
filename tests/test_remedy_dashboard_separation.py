import unittest
from pathlib import Path
class RemedyDashboardSeparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.source = Path("main.py").read_text(encoding="utf-8")
    def test_remedy_has_its_own_screen_and_builder(self):
        self.assertIn('Screen(name="remedy")', self.source)
        self.assertIn("def _build_remedy_dashboard(self)", self.source)
    def test_dashboard_exposes_two_catalogue_actions(self):
        self.assertIn("All Yantras list", self.source)
        self.assertIn("All Mantras list", self.source)
    def test_remedy_is_a_separate_navigation_destination(self):
        self.assertIn('("remedy","Remedy: Yantra and Mantra")', self.source)
if __name__ == "__main__": unittest.main()
