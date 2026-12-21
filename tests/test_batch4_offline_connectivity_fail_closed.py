import unittest
from unittest.mock import patch
from core.connectivity import internet_diagnostics, internet_is_available

class OfflineConnectivityFailClosedTests(unittest.TestCase):
    @patch("core.connectivity._is_android_runtime",return_value=False)
    @patch("core.connectivity._https_probe",return_value={"reachable":False,"status":None,"error":"network unavailable"})
    def test_failed_https_probe_reports_disconnected(self,probe,android):
        result=internet_diagnostics()
        self.assertFalse(result["connected"])
        self.assertFalse(result["https_reachable"])
    @patch("core.connectivity._is_android_runtime",return_value=False)
    @patch("core.connectivity._https_probe",side_effect=OSError("offline"))
    def test_probe_exception_does_not_report_connected(self,probe,android):
        result=internet_diagnostics()
        self.assertFalse(result["connected"])
        self.assertIn("OSError",result["https_error"])

if __name__=="__main__": unittest.main()
