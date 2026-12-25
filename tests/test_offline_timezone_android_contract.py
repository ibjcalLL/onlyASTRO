"""Android packaging and runtime contract for offline birthplace timezones."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def _pinned_version(text, package):
    match = re.search(rf"(?:^|[,\\s]){re.escape(package)}==([0-9.]+)", text, re.M)
    return match.group(1) if match else None


def test_timezonefinder_and_h3_are_host_only_not_android_binary_dependencies():
    buildozer = (ROOT / "buildozer.spec").read_text(encoding="utf-8")
    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")

    # Host tooling and the full test suite retain offline polygon resolution.
    assert _pinned_version(requirements, "timezonefinder") == "6.0.1"
    assert _pinned_version(requirements, "h3") == "3.7.7"

    # python-for-android installs pip requirements with --only-binary=:all:.
    # H3 3.7.7 has no Android/CPython 3.11 wheel, so it must not be requested
    # by the APK build. core.places falls back to its bounded HTTPS timezone
    # lookup or an explicitly selected IANA timezone on Android.
    assert _pinned_version(buildozer, "timezonefinder") is None
    assert _pinned_version(buildozer, "h3") is None


def test_offline_timezonefinder_resolves_representative_global_points():
    from timezonefinder import TimezoneFinder

    finder = TimezoneFinder()
    # City-centre points deliberately avoid political timezone boundaries.
    assert finder.timezone_at(lat=22.5726, lng=88.3639) == "Asia/Kolkata"
    assert finder.timezone_at(lat=51.5072, lng=-0.1276) == "Europe/London"
    assert finder.timezone_at(lat=40.7128, lng=-74.0060) == "America/New_York"


def test_resolver_prefers_offline_lookup_without_calling_network(monkeypatch):
    from core import places

    class FakeFinder:
        def timezone_at(self, *, lat, lng):
            assert (lat, lng) == (22.5726, 88.3639)
            return "Asia/Kolkata"

    monkeypatch.setattr(places, "_TIMEZONE_FINDER", FakeFinder())
    monkeypatch.setattr(
        places, "_online_timezone_lookup",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("network fallback called")),
    )
    assert places.resolve_timezone_id(22.5726, 88.3639) == "Asia/Kolkata"
    monkeypatch.setattr(places, "_TIMEZONE_FINDER", None)


def test_resolver_uses_online_fallback_when_offline_package_is_unavailable(monkeypatch):
    from core import places

    monkeypatch.setattr(places, "_TIMEZONE_FINDER", None)
    monkeypatch.setattr(places, "_online_timezone_lookup", lambda *_args, **_kwargs: "Asia/Kolkata")
    # Simulate an import failure without depending on the host environment.
    import builtins
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "timezonefinder":
            raise ImportError("simulated missing offline package")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    assert places.resolve_timezone_id(22.5726, 88.3639) == "Asia/Kolkata"
