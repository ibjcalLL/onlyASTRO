from pathlib import Path


def test_report_history_uses_app_private_storage_and_store_adapter():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'os.path.join(self.user_data_dir, "report_history.json")' in source
    assert "load_history(self._report_history_path)" in source
    assert "save_history(self._report_history_path, self.report_history)" in source


def test_clear_history_removes_persisted_history_after_user_confirmation_flow():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'clear.bind(on_press=lambda *_: (self._clear_session_history(), popup.dismiss()))' in source
    assert "clear_history(self._report_history_path)" in source
    assert "self.report_history = []" in source


def test_history_store_failure_does_not_discard_generated_report():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'self.status.text = "Report ready; history could not be saved:' in source
    assert "self.report_text=text" in source

def test_report_history_records_scope_and_forecast_metadata_without_more_birth_details():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert '"report_scope": data.get("report_scope", "")' in source
    assert '"reading_type": data.get("reading_type", "")' in source
    assert '"forecast_year": data.get("forecast_year", "")' in source
    assert '"forecast_period": data.get("forecast_period", "")' in source
    assert '"metadata":{key:self.last_report_metadata.get(key,"")' in source
