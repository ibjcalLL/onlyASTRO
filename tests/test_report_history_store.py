import json

from core.report_history_store import (
    MAX_HISTORY_RECORDS, clear_history, load_history, normalize_history, save_history,
)


def test_history_round_trip_preserves_native_scripts_and_limits_records(tmp_path):
    path = tmp_path / "history.json"
    records = [{"name": "রিপোর্ট", "date": "2026-12-21", "text": "বাংলা — हिन्दी"}]
    records.extend({"name": str(i), "date": "today", "text": "report"} for i in range(30))
    save_history(path, records)
    loaded = load_history(path)
    assert len(loaded) == MAX_HISTORY_RECORDS
    assert loaded[0]["name"] == "রিপোর্ট"
    assert loaded[0]["text"] == "বাংলা — हिन्दी"


def test_malformed_history_is_ignored_and_invalid_rows_are_filtered(tmp_path):
    path = tmp_path / "history.json"
    path.write_text("{broken", encoding="utf-8")
    assert load_history(path) == []
    assert normalize_history([None, {"name": "ok", "date": "today", "text": "valid"},
                              {"name": 4, "date": "today", "text": "invalid"}]) == [
        {"name": "ok", "date": "today", "text": "valid"}
    ]


def test_clear_history_atomically_persists_empty_records(tmp_path):
    path = tmp_path / "history.json"
    save_history(path, [{"name": "A", "date": "today", "text": "report"}])
    clear_history(path)
    assert load_history(path) == []
    assert json.loads(path.read_text(encoding="utf-8"))["records"] == []


def test_oversized_report_record_is_not_persisted():
    assert normalize_history([{"name": "A", "date": "today", "text": "x" * 500_001}]) == []

def test_history_round_trip_preserves_safe_report_generation_metadata(tmp_path):
    path = tmp_path / "history.json"
    record = {
        "name": "Test", "date": "2026-12-21", "text": "Report",
        "metadata": {"report_scope": "Details Report", "reading_type": "Comparative Integrated Predictions",
                     "forecast_year": 2027, "unexpected": object()},
    }
    save_history(path, [record])
    loaded = load_history(path)
    assert loaded[0]["metadata"] == {
        "report_scope": "Details Report",
        "reading_type": "Comparative Integrated Predictions",
        "forecast_year": "2027",
    }
