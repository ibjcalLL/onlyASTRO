from core.comparative_readings import calculate_numerology


def test_personal_cycles_are_anchored_to_explicit_reference_date():
    first = calculate_numerology("Ada Lovelace", "2000-01-01", "2026-12-21")
    next_year = calculate_numerology("Ada Lovelace", "2000-01-01", "2027-01-01")
    a = first["Pythagorean Extended"]
    b = next_year["Pythagorean Extended"]
    assert a["reference_date"] == "2026-12-21"
    assert b["reference_date"] == "2027-01-01"
    assert (a["personal_year"], a["personal_month"], a["personal_day"]) == (3, 6, 9)
    assert (b["personal_year"], b["personal_month"], b["personal_day"]) == (4, 5, 6)


def test_repeated_reference_date_produces_identical_cycle_values():
    one = calculate_numerology("Ada", "2000-01-01", "2026-12-21")
    two = calculate_numerology("Ada", "2000-01-01", "2026-12-21")
    assert one["Pythagorean Extended"] == two["Pythagorean Extended"]
