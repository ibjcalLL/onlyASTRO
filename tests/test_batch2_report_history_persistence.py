import tempfile
import unittest
from pathlib import Path
from core.report_history_store import MAX_HISTORY_RECORDS, load_history, normalize_history, save_history

class ReportHistoryPersistenceTests(unittest.TestCase):
    def test_history_is_bounded(self):
        records=[{"name":str(i),"date":"2000-01-01","text":"report"} for i in range(MAX_HISTORY_RECORDS+5)]
        self.assertEqual(len(normalize_history(records)),MAX_HISTORY_RECORDS)
    def test_invalid_records_are_skipped(self):
        self.assertEqual(len(normalize_history([None,{"name":"A","date":"2000-01-01","text":"ok"}])),1)
    def test_malformed_file_returns_empty_history(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"history.json"; p.write_text("{broken",encoding="utf-8")
            self.assertEqual(load_history(p),[])
    def test_save_load_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"history.json"; records=[{"name":"A","date":"2000-01-01","text":"Report"}]
            save_history(p,records); self.assertEqual(load_history(p),records)

if __name__ == "__main__": unittest.main()
