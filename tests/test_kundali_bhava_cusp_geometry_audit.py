import unittest
from core.kundali_bhava_cusp_geometry_audit import audit_bhava_cusps
class TestBhavaCuspAudit(unittest.TestCase):
 def test_equal(self): self.assertEqual(audit_bhava_cusps(list(range(0,360,30)))["status"],"valid")
 def test_wrap(self): self.assertEqual(audit_bhava_cusps([330,0,30,60,90,120,150,180,210,240,270,300])["status"],"valid")
 def test_duplicate(self): self.assertEqual(audit_bhava_cusps([0,0,60,90,120,150,180,210,240,270,300,330])["status"],"invalid")
if __name__=="__main__":unittest.main()
