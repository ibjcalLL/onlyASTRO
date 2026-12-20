from core.comparative_readings import calculate_numerology


def test_pythagorean_results_retain_compound_totals_before_reduction():
    result = calculate_numerology("Ada", "2000-01-01", "2026-12-21")
    values = result["Pythagorean"]
    assert values["life_path_compound_total"] == 4
    assert values["life_path"] == 4
    assert values["expression_compound_total"] == 6
    assert values["expression"] == 6


def test_empty_name_keeps_name_compound_total_explicitly_unavailable():
    result = calculate_numerology("", "2000-01-01", "2026-12-21")
    values = result["Pythagorean"]
    assert values["expression"] is None
    assert values["expression_compound_total"] is None
