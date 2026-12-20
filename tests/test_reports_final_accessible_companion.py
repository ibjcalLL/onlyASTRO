from core.report_accessibility import build_accessible_text


def test_accessible_companion_has_language_metadata_and_native_scripts():
    result = build_accessible_text(
        "[b]বাংলা[/b] এবং [i]हिन्दी[/i]",
        {"title": "ব্যক্তিগত প্রতিবেদন", "subject": "Forecast"},
        "bn",
    )
    assert "Language: bn" in result
    assert "ব্যক্তিগত প্রতিবেদন" in result
    assert "বাংলা এবং हिन्दी" in result
    assert "[b]" not in result and "[i]" not in result
