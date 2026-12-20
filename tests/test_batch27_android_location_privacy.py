"""Batch 27: Android birthplace selection must not request device location."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_buildozer_requests_only_network_permissions_for_birthplace_lookup():
    source = (ROOT / "buildozer.spec").read_text(encoding="utf-8")
    permission_line = next(line.strip() for line in source.splitlines() if line.strip().startswith("android.permissions"))
    assert permission_line == "android.permissions = INTERNET, ACCESS_NETWORK_STATE"
    assert "ACCESS_FINE_LOCATION" not in source
    assert "ACCESS_COARSE_LOCATION" not in source

def test_birthplace_documentation_explicitly_excludes_device_gps():
    source = (ROOT / "LOCATION_LOOKUP.md").read_text(encoding="utf-8").lower()
    assert "does not request, read, track" in source
    assert "no gps" in source
    assert "no android location permission" in source
