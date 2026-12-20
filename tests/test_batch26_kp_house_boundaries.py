from core.kp_engine import _house_from_cusps


def test_kp_cusp_boundary_belongs_to_house_starting_at_cusp():
    cusps = {house: (house - 1) * 30.0 for house in range(1, 13)}
    assert _house_from_cusps(0.0, cusps) == 1
    assert _house_from_cusps(30.0, cusps) == 2
    assert _house_from_cusps(359.999, cusps) == 12


def test_kp_house_lookup_handles_zero_degree_wraparound():
    cusps = {house: (350.0 + (house - 1) * 30.0) % 360 for house in range(1, 13)}
    assert _house_from_cusps(350.0, cusps) == 1
    assert _house_from_cusps(20.0, cusps) == 2
