import unittest

from core.kundali_shadbala_total_audit import audit_shadbala_totals, COMPONENTS


class ShadbalaTotalAuditTests(unittest.TestCase):
    def test_correct_total_passes(self):
        values = dict(zip(COMPONENTS, [10, 20, 30, 40, 50, 60]))
        values["total"] = 210
        self.assertEqual(audit_shadbala_totals({"Sun": values})["status"], "complete")

    def test_total_mismatch_is_reported(self):
        values = dict(zip(COMPONENTS, [10, 20, 30, 40, 50, 60]))
        values["total"] = 200
        result = audit_shadbala_totals({"Sun": values})
        self.assertEqual(result["planets"]["Sun"]["status"], "total_mismatch")

    def test_missing_component_is_not_zero_filled(self):
        values = {name: 1 for name in COMPONENTS if name != "drik"}
        result = audit_shadbala_totals({"Moon": values})
        self.assertEqual(result["planets"]["Moon"]["missing"], ["drik"])

    def test_invalid_component_and_tolerance_rejected(self):
        values = dict.fromkeys(COMPONENTS, 1)
        values["drik"] = float("nan")
        self.assertEqual(audit_shadbala_totals({"Sun": values})["status"], "issues_found")
        with self.assertRaises(ValueError):
            audit_shadbala_totals({"Sun": dict.fromkeys(COMPONENTS, 1)}, tolerance=-1)


if __name__ == "__main__":
    unittest.main()
