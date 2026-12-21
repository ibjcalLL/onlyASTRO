import unittest
from core.kundali_yoga_evidence_coverage import audit_yoga_evidence
class TestYogaEvidence(unittest.TestCase):
 def test_complete(self): self.assertEqual(audit_yoga_evidence([{"name":"X","rule":"Y","source_reference":"Z","observed_factors":["Sun"]}])["status"],"complete")
 def test_missing_source(self): self.assertEqual(audit_yoga_evidence([{"name":"X","rule":"Y"}])["status"],"issues_found")
if __name__=="__main__":unittest.main()
