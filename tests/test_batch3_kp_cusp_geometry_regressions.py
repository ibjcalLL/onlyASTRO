import unittest
from core.kp_cusp_validation import validate_cusp_geometry

class KPCuspGeometryRegressionTests(unittest.TestCase):
    def test_wraparound_cusps_form_complete_circle(self):
        cusps={i:(350+(i-1)*30)%360 for i in range(1,13)}
        result=validate_cusp_geometry(cusps)
        self.assertAlmostEqual(result["total_arc_degrees"],360.0)
    def test_duplicate_cusp_is_rejected(self):
        cusps={i:(i-1)*30.0 for i in range(1,13)}
        cusps[12]=cusps[11]
        with self.assertRaises(ValueError): validate_cusp_geometry(cusps)
    def test_boolean_cusp_is_rejected(self):
        cusps={i:(i-1)*30.0 for i in range(1,13)}
        cusps[1]=True
        with self.assertRaises((TypeError,ValueError)): validate_cusp_geometry(cusps)

if __name__=="__main__": unittest.main()
