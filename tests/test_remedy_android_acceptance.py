import unittest
from core.remedy_android_acceptance import ANDROID_REMEDY_ACCEPTANCE, remedy_android_acceptance_complete
class RemedyAndroidAcceptanceTests(unittest.TestCase):
    def test_matrix_has_five_distinct_release_checks(self):
        self.assertEqual(len(ANDROID_REMEDY_ACCEPTANCE), 5)
        self.assertEqual(len({name for name, _ in ANDROID_REMEDY_ACCEPTANCE}), 5)
    def test_acceptance_requires_explicit_pass_for_every_check(self):
        self.assertFalse(remedy_android_acceptance_complete({}))
        passed = {name: True for name, _ in ANDROID_REMEDY_ACCEPTANCE}
        self.assertTrue(remedy_android_acceptance_complete(passed))
        passed[next(iter(passed))] = False
        self.assertFalse(remedy_android_acceptance_complete(passed))
if __name__ == "__main__": unittest.main()
