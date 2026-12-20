from core.shadbala_engine import calculate_uchcha_bala, EXALTATION_LONGITUDES


def test_uchcha_bala_is_maximum_at_exact_exaltation():
    result = calculate_uchcha_bala(EXALTATION_LONGITUDES)
    assert all(row["virupas"] == 60.0 for row in result.values())


def test_uchcha_bala_is_zero_at_opposite_debilitation_point():
    positions = {planet: (longitude + 180.0) % 360 for planet, longitude in EXALTATION_LONGITUDES.items()}
    result = calculate_uchcha_bala(positions)
    assert all(row["virupas"] == 0.0 for row in result.values())
