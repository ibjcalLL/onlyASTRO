from pathlib import Path


def test_home_exposes_name_date_time_and_birthplace_inputs():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    for field in ('("name","Name"', '("date","Date of Birth"', '("time","Time of Birth"', '("place","Place of Birth'):
        assert field in source


def test_birth_date_and_time_changes_refresh_completion_status():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "field.on_value_selected = lambda *_: self._update_birth_details_status()" in source
    assert "birth_details_completion(values)" in source
