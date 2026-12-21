import math
import unittest
from core.house_systems import placidus_house_cusps

class PlacidusCuspGeometryRegressionTests(unittest.TestCase):
    def test_twelve_cusps_are_finite_and_normalized(self):
        cusps=placidus_house_cusps(2451545.0,22.57,88.36)
        self.assertEqual(set(cusps),set(range(1,13)))
        self.assertTrue(all(math.isfinite(v) and 0<=v<360 for v in cusps.values()))
    def test_opposite_cusps_are_180_degrees_apart(self):
        cusps=placidus_house_cusps(2451545.0,22.57,88.36)
        for a,b in ((1,7),(2,8),(3,9),(4,10),(5,11),(6,12)):
            self.assertAlmostEqual((cusps[b]-cusps[a])%360,180.0,places=6)
    def test_extreme_latitude_fails_explicitly_when_placidus_is_undefined(self):
        with self.assertRaises(ValueError):
            placidus_house_cusps(2451545.0,89.9,0.0)

if __name__=="__main__": unittest.main()
