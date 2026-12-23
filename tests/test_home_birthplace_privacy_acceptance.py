from pathlib import Path


def test_home_birthplace_form_keeps_search_and_selector_without_overflowing_guidance():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "Choose Birthplace from List" in source
    assert "Select the actual town, village or city of birth" not in source
    assert "Select the exact match before chart calculation." not in source
    assert "You can enter the birthplace manually." in source


def test_birthplace_flow_does_not_use_device_location():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "The app does not request GPS or use device location." in source
    assert "gps.configure(" not in source
