from core.native_numerology import greek_isopsephy


def test_greek_case_and_final_sigma_are_consistent():
    assert greek_isopsephy("λόγος")["total"] == greek_isopsephy("ΛΌΓΟΣ")["total"]


def test_greek_tonos_and_punctuation_do_not_change_letter_total():
    assert greek_isopsephy("Άλφα")["total"] == greek_isopsephy("Αλφα")["total"]
    assert greek_isopsephy("Α-Β-Γ!")["total"] == 6


def test_greek_archaic_numeral_signs_are_retained():
    result = greek_isopsephy("ϛϟϡ")
    assert [row["value"] for row in result["letters"]] == [6, 90, 900]
    assert result["total"] == 996
