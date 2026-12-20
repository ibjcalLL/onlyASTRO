import unittest
from core.remedy_catalog import MANTRAS, YANTRAS
from core.remedy_content_audit import audit_remedy_content

class RemedyContentAuditTests(unittest.TestCase):
    def test_current_catalogues_have_purpose_usage_and_process(self):
        self.assertEqual(audit_remedy_content(YANTRAS, MANTRAS), [])

    def test_missing_content_is_reported_with_entry_and_field(self):
        entry = {"name": "Example", "purpose": "Purpose", "use": "", "process": "Process"}
        self.assertEqual(audit_remedy_content([entry], []), [{"kind": "yantra", "name": "Example", "field": "use", "status": "missing"}])

if __name__ == "__main__":
    unittest.main()
