from core.comparative_readings import calculate_numerology


def test_extended_name_numbers_keep_component_totals():
    result = calculate_numerology("Ada Lovelace", "1815-12-10", "2026-12-21")
    extended = result["Pythagorean Extended"]
    assert extended["soul_urge_compound_total"] > 0
    assert extended["personality_compound_total"] > 0
    assert extended["soul_urge"] is not None
    assert extended["personality"] is not None


def test_empty_name_has_no_soul_or_personality_total():
    extended = calculate_numerology("", "1815-12-10", "2026-12-21")["Pythagorean Extended"]
    assert extended["soul_urge_compound_total"] is None
    assert extended["personality_compound_total"] is None
