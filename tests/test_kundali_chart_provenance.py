import unittest
from core.kundali_chart_provenance import build_chart_provenance,FIELDS
class TestChartProvenance(unittest.TestCase):
 def test_hash(self):
  m={k:"declared" for k in FIELDS};r=build_chart_provenance(m,{"b":2,"a":1});self.assertEqual(len(r["input_sha256"]),64);self.assertFalse(r["personal_input_included"])
 def test_stable_order(self):
  m={k:"declared" for k in FIELDS};self.assertEqual(build_chart_provenance(m,{"a":1,"b":2})["input_sha256"],build_chart_provenance(m,{"b":2,"a":1})["input_sha256"])
 def test_missing_metadata(self):
  with self.assertRaises(ValueError):build_chart_provenance({}, {})
if __name__=="__main__":unittest.main()
