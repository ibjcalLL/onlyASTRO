import unittest
from core.kp_engine import calculate_ruling_planets

class KPRulingPlanetsContractTests(unittest.TestCase):
    def test_result_contains_five_distinct_role_fields(self):
        result=calculate_ruling_planets(2451545.0,120.0,45.0)
        self.assertEqual(set(result["roles"]),{"weekday_lord","ascendant_sign_lord","ascendant_star_lord","moon_sign_lord","moon_star_lord"})
        self.assertTrue(all(result["roles"].values()))
    def test_non_finite_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_ruling_planets(float("nan"),120.0,45.0)
    def test_boolean_input_is_not_silently_accepted(self):
        with self.assertRaises(ValueError):
            calculate_ruling_planets(True,120.0,45.0)

if __name__=="__main__": unittest.main()
