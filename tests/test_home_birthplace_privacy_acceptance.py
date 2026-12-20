from pathlib import Path


def test_home_explains_exact_birthplace_selection_and_manual_fallback():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "Select the actual town, village or city of birth" in source
    assert "Select the exact match before chart calculation." in source
    assert "You can enter the birthplace manually." in source


def test_birthplace_flow_does_not_use_device_location():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "The app does not request GPS or use device location." in source
    assert "gps.configure(" not in source
