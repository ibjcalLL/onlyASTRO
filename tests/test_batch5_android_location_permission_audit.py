from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def test_birthplace_lookup_does_not_request_device_location_permissions():
    spec=(ROOT/"buildozer.spec").read_text(encoding="utf-8")
    permission=next(line.strip() for line in spec.splitlines() if line.strip().startswith("android.permissions"))
    assert "INTERNET" in permission
    assert "ACCESS_NETWORK_STATE" in permission
    assert "ACCESS_FINE_LOCATION" not in permission
    assert "ACCESS_COARSE_LOCATION" not in permission
