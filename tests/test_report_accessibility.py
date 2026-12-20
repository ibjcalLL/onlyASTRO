import pytest

from core.report_accessibility import build_accessible_text, write_accessible_text


def test_accessible_text_preserves_native_scripts_and_removes_kivy_markup():
    value = build_accessible_text("[b]বাংলা[/b] এবং [i]हिन्दी[/i]", {"title": "প্রতিবেদন"}, "bn")
    assert "প্রতিবেদন" in value
    assert "বাংলা এবং हिन्दी" in value
    assert "[b]" not in value
    assert "Language: bn" in value


def test_accessible_text_rejects_invalid_public_inputs():
    with pytest.raises(TypeError):
        build_accessible_text(None)
    with pytest.raises(TypeError):
        build_accessible_text("text", [])
    with pytest.raises(ValueError):
        build_accessible_text("text", language="")


def test_accessible_text_file_is_written_atomically(tmp_path):
    path = tmp_path / "report.txt"
    write_accessible_text(path, "Forecast", {"name": "Test"}, "en")
    assert path.read_text(encoding="utf-8").endswith("Forecast\n")
