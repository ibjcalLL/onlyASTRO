"""Structured provenance and limitation disclosures for forecast sections."""
REQUIRED_FIELDS = ("engine", "zodiac", "ayanamsa", "time_basis", "sampling", "limitations")

def build_forecast_provenance(*, engine, zodiac, ayanamsa, time_basis, sampling, limitations):
    values = locals()
    normalized = {}
    for key in REQUIRED_FIELDS:
        value = values[key]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{key} must be a non-empty string")
        normalized[key] = value.strip()
    return normalized

def validate_forecast_provenance(value):
    if not isinstance(value, dict):
        return False
    return all(isinstance(value.get(key), str) and bool(value[key].strip()) for key in REQUIRED_FIELDS)
