from core.comparative_readings import calculate_numerology


def test_personal_cycle_results_are_deterministic_for_reference_date():
    first = calculate_numerology("Ada Lovelace", "2000-01-01", "2026-12-21")
    second = calculate_numerology("Ada Lovelace", "2000-01-01", "2026-12-21")
    assert first["Pythagorean Extended"] == second["Pythagorean Extended"]


def test_cycle_reference_date_is_returned_not_implicit():
    result = calculate_numerology("Ada Lovelace", "2000-01-01", "2026-12-21")
    assert result["Pythagorean Extended"]["reference_date"] == "2026-12-21"
