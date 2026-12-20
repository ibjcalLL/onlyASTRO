from core.comparative_readings import calculate_numerology


def test_empty_and_whitespace_names_have_explicit_unavailable_name_numbers():
    for name in ("", "   ", "\t\n"):
        result = calculate_numerology(name, "2000-01-01", "2026-12-21")
        assert result["Pythagorean"]["expression"] is None
        assert result["Pythagorean"]["expression_compound_total"] is None
        assert result["Chaldean"]["name_number"] is None
        assert result["Chaldean"]["compound_name_total"] is None
        assert result["Pythagorean Extended"]["soul_urge"] is None
        assert result["Pythagorean Extended"]["personality"] is None
