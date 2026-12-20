from pathlib import Path


def test_palm_photos_are_disabled_until_explicit_opt_in():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "self.palm_photo_enabled = False" in source
    assert "self.palm_photo_checkbox = CheckBox(active=False" in source
    assert "self.palm_photo_card.disabled = True" in source


def test_home_discloses_reference_only_palm_photo_capability():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "does not automatically label named palm lines" in source
