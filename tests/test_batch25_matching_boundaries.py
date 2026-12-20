import pytest
from core.horoscope_matching import validate_birth_profile


def base_profile():
    return {"name":"A", "date":"1995-04-12", "time":"08:30", "place":"Kolkata", "latitude":22.57, "longitude":88.36, "timezone_id":"Asia/Kolkata"}


@pytest.mark.parametrize("longitude", [181, -181, float("nan"), True])
def test_matching_rejects_invalid_longitude(longitude):
    data = base_profile(); data["longitude"] = longitude
    with pytest.raises((TypeError, ValueError)):
        validate_birth_profile(data, "bride")
