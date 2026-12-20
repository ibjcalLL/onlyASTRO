import unittest
from core.remedy_disclosures import remedy_disclosures

class RemedyDisclosureTests(unittest.TestCase):
    def test_disclosures_cover_scope_outcomes_and_qualified_guidance(self):
        text = " ".join(remedy_disclosures()).casefold()
        for phrase in ("not an exhaustive catalogue", "do not guarantee outcomes", "qualified tradition-specific guidance"):
            self.assertIn(phrase, text)

if __name__ == "__main__":
    unittest.main()
