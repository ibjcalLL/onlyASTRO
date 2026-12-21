"""Home can clear shared birth details without deleting report history or exports."""
from pathlib import Path


def test_home_exposes_a_confirmed_clear_birth_details_action():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'text="Clear shared birth details"' in source
    assert "clear_birth_details.bind(on_press=self._clear_birth_details_prompt)" in source
    prompt = source.split("def _clear_birth_details_prompt", 1)[1].split(
        "def _clear_birth_details", 1
    )[0]
    assert "Saved reports and exported PDFs will not be changed." in prompt


def test_clear_birth_details_resets_canonical_values_and_place_verification_only():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    method = source.split("def _clear_birth_details(self)", 1)[1].split(
        "def _save_report_language", 1
    )[0]
    for key in ('"name"', '"place"', '"date"', '"time"'):
        assert key in method
    assert 'field.value = ""' in method
    assert "self._birthplace_verified = None" in method
    assert "self._update_birth_details_status()" in method
    assert "self.report_history" not in method
    assert "delete_exported_reports" not in method
