"""Strict validation for divisional chart longitude and sign mappings."""
import math

SUPPORTED_VARGAS = (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60)


def validate_varga_inputs(positions, divisional_factors=SUPPORTED_VARGAS):
    if not isinstance(positions, dict) or not positions:
        raise ValueError("positions must be a non-empty mapping")
    normalized = {}
    for planet, value in positions.items():
        if not isinstance(planet, str) or not planet.strip():
            raise ValueError("planet names must be non-empty strings")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"longitude for {planet} must be numeric")
        if not math.isfinite(float(value)):
            raise ValueError(f"longitude for {planet} must be finite")
        normalized[planet] = float(value) % 360.0
    factors = tuple(divisional_factors)
    if not factors or any(isinstance(f, bool) or f not in SUPPORTED_VARGAS for f in factors):
        raise ValueError("divisional_factors contains an unsupported factor")
    if len(set(factors)) != len(factors):
        raise ValueError("divisional_factors must not contain duplicates")
    return {"positions": normalized, "divisional_factors": factors}


def validate_varga_sign_map(sign_map, expected_planets=None):
    if not isinstance(sign_map, dict):
        raise TypeError("sign_map must be a mapping")
    if expected_planets is not None and set(sign_map) != set(expected_planets):
        raise ValueError("varga sign map planet coverage does not match expected planets")
    for planet, sign_index in sign_map.items():
        if isinstance(sign_index, bool) or not isinstance(sign_index, int):
            raise TypeError(f"sign index for {planet} must be an integer")
        if not 0 <= sign_index <= 11:
            raise ValueError(f"sign index for {planet} must be between 0 and 11")
    return dict(sign_map)
