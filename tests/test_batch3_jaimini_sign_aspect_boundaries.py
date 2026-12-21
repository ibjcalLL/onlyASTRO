import unittest
from core.jaimini_engine import sign_aspects

class JaiminiSignAspectBoundaryTests(unittest.TestCase):
    def test_movable_sign_aspects_fixed_signs_except_adjacent(self):
        self.assertEqual(sign_aspects(0),(4,7,10))
    def test_dual_sign_aspects_other_dual_signs(self):
        self.assertEqual(sign_aspects(2),(5,8,11))
    def test_boolean_and_out_of_range_signs_are_rejected(self):
        for value in (True,-1,12,"1"):
            with self.subTest(value=value):
                with self.assertRaises((TypeError,ValueError)): sign_aspects(value)

if __name__=="__main__": unittest.main()
