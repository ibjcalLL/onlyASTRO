import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class OnlineOnlyPolicyTests(unittest.TestCase):
    def test_report_history_is_not_persisted_to_disk(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertNotIn("reports.json", source)
        self.assertNotIn("json.dump", source)
        self.assertNotIn("json.load", source)
        self.assertIn("self.report_history=[]", source)
        self.assertIn("self.report_history.insert", source)
    def test_user_supplied_values_are_escaped_before_kivy_markup(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn('replace("[", "&bl;").replace("]", "&br;")', source)
        self.assertIn("safe_markup(data['name'])", source)
        self.assertIn("safe_markup(place)", source)
        self.assertIn('safe_markup(r.get("name",""))', source)


if __name__ == "__main__":
    unittest.main()
