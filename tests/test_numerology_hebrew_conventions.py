from core.native_numerology import hebrew_gematria


def test_hebrew_standard_final_letters_keep_ordinary_values():
    expected = {"ך": 20, "ם": 40, "ן": 50, "ף": 80, "ץ": 90}
    for letter, value in expected.items():
        assert hebrew_gematria(letter, "standard")["total"] == value


def test_hebrew_mispar_gadol_final_letters_use_extended_values():
    expected = {"ך": 500, "ם": 600, "ן": 700, "ף": 800, "ץ": 900}
    for letter, value in expected.items():
        result = hebrew_gematria(letter, "gadol")
        assert result["total"] == value
        assert result["mode"] == "Mispar Gadol"


def test_hebrew_per_letter_audit_matches_total():
    result = hebrew_gematria("אבג")
    assert sum(row["value"] for row in result["letters"]) == result["total"]
