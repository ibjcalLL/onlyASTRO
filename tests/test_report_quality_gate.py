import unittest
from core.report_quality_gate import evaluate_report_quality
class ReportQualityGateTests(unittest.TestCase):
 def test_complete_report_passes(self):
  p={"engine":"engine","zodiac":"sidereal","ayanamsa":"Lahiri","time_basis":"UTC","sampling":"monthly","limitations":"approximate"}
  self.assertTrue(evaluate_report_quality({"summary":"বাংলা","method":"Lahiri"},("summary","method"),p)["ok"])
 def test_missing_section_blocks_release(self):
  self.assertFalse(evaluate_report_quality({"summary":"Forecast"},("summary","method"))["ok"])
