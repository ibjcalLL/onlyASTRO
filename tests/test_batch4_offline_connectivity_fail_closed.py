import unittest
from unittest.mock import patch
from core import connectivity

class OfflineConnectivityFailClosedTests(unittest.TestCase):
    @patch("core.connectivity._is_android_runtime",return_value=False)
    @patch("core.connectivity._https_probe",return_value=(False,"network unavailable"))
    def test_failed_https_probe_reports_offline(self,probe,android):
        result=connectivity.check_internet_connection()
        self.assertFalse(result["online"])
    @patch("core.connectivity._is_android_runtime",return_value=False)
    @patch("core.connectivity._https_probe",side_effect=OSError("offline"))
    def test_probe_exception_does_not_report_online(self,probe,android):
        result=connectivity.check_internet_connection()
        self.assertFalse(result["online"])

if __name__=="__main__": unittest.main()
