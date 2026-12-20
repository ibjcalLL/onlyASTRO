from core.report_history_store import clear_history, load_history, save_history


def test_history_round_trip_is_unicode_safe_and_bounded(tmp_path):
    path = tmp_path / "history.json"
    rows = [{"name": "জ্যোতিষ", "date": "2026-12-21", "text": "বাংলা — हिन्दी"}]
    save_history(path, rows)
    assert load_history(path)[0]["text"] == "বাংলা — हिन्दी"
    clear_history(path)
    assert load_history(path) == []


def test_history_rejects_oversized_report_text(tmp_path):
    path = tmp_path / "history.json"
    save_history(path, [{"name": "A", "date": "today", "text": "x" * 500_001}])
    assert load_history(path) == []
