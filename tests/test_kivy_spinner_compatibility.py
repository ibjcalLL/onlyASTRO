from pathlib import Path


def test_main_spinner_does_not_pass_unsupported_dropdown_width():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'kwargs.setdefault("dropdown_width"' not in source
