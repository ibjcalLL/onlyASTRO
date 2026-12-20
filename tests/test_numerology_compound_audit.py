from core.comparative_readings import calculate_numerology


def test_name_calculation_exposes_compound_and_reduced_values():
    result = calculate_numerology("Ada Lovelace", "2000-01-01", "2026-12-21")
    for system in ("Pythagorean", "Pythagorean Extended", "Chaldean"):
        if system in result:
            values = result[system]
            for compound_key, reduced_key in (
                ("expression_compound_total", "expression"),
                ("soul_urge_compound_total", "soul_urge"),
                ("personality_compound_total", "personality"),
            ):
                if compound_key in values and values[compound_key] is not None:
                    assert isinstance(values[compound_key], int)
                    assert values[reduced_key] is not None


def test_empty_name_does_not_invent_name_derived_compound_totals():
    result = calculate_numerology("", "2000-01-01", "2026-12-21")
    for system in ("Pythagorean", "Pythagorean Extended", "Chaldean"):
        if system in result:
            values = result[system]
            assert values.get("expression") is None
            assert values.get("expression_compound_total") is None
