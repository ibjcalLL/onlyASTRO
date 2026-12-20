from pathlib import Path


def test_identity_is_optional_and_has_non_disclosure_choice():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'Gender / identity (optional)' in source
    assert '"Prefer not to say"' in source


def test_required_birth_completion_does_not_depend_on_identity_or_photos():
    source = (Path(__file__).resolve().parents[1] / "core" / "home_dashboard_contract.py").read_text(encoding="utf-8")
    assert 'REQUIRED_BIRTH_FIELDS = ("Name", "Date", "Time", "Birthplace")' in source
    assert "Gender" not in source and "photo" not in source
