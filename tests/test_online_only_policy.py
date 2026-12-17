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


if __name__ == "__main__":
    unittest.main()
