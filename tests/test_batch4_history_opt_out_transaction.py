import unittest
from core.report_history_preferences import apply_history_preference

class Config:
    def __init__(self): self.values={}; self.writes=0
    def set(self,section,key,value): self.values[(section,key)]=value
    def write(self): self.writes+=1

class HistoryOptOutTransactionTests(unittest.TestCase):
    def test_opt_out_clears_before_persisting_preference(self):
        config=Config(); calls=[]
        result=apply_history_preference(config,"history.json",False,lambda path:calls.append(path))
        self.assertFalse(result); self.assertEqual(calls,["history.json"])
        self.assertEqual(config.values[("preferences","save_report_history")],"false")
        self.assertEqual(config.writes,1)
    def test_clear_failure_does_not_commit_opt_out(self):
        config=Config()
        def fail(path): raise OSError("storage unavailable")
        with self.assertRaises(OSError): apply_history_preference(config,"history.json",False,fail)
        self.assertEqual(config.values,{})
        self.assertEqual(config.writes,0)
    def test_enable_does_not_clear_existing_records(self):
        config=Config(); calls=[]
        self.assertTrue(apply_history_preference(config,"history.json",True,lambda path:calls.append(path)))
        self.assertEqual(calls,[])

if __name__=="__main__": unittest.main()
