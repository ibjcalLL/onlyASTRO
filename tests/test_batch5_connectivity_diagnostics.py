import unittest
from unittest.mock import patch
from core.connectivity import internet_diagnostics, internet_is_available

class ConnectivityDiagnosticsTests(unittest.TestCase):
    @patch("core.connectivity._is_android_runtime",return_value=False)
    @patch("core.connectivity._https_probe",return_value={"reachable":False,"status":None,"error":"offline"})
    def test_desktop_probe_failure_is_disconnected(self,probe,android):
        result=internet_diagnostics()
        self.assertFalse(result["connected"])
        self.assertFalse(result["https_reachable"])
    @patch("core.connectivity._is_android_runtime",return_value=False)
    @patch("core.connectivity._https_probe",return_value={"reachable":True,"status":204,"error":""})
    def test_successful_https_probe_is_connected(self,probe,android):
        self.assertTrue(internet_is_available())

if __name__=="__main__": unittest.main()
