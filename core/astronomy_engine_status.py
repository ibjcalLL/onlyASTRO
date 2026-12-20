"""Runtime contract and provenance for the Astronomy Engine backend.

This module does not claim higher numerical accuracy than the upstream engine.
It makes the installed package/version and coordinate conventions inspectable,
and fails early if the pinned backend no longer exposes the API we rely on.
"""
from importlib.metadata import PackageNotFoundError, version

import astronomy


PACKAGE_NAME = "astronomy-engine"
DECLARED_ACCURACY_ARCSEC = 60.0
COORDINATE_CONVENTION = "apparent geocentric ecliptic-of-date"
TIME_CONVENTION = "UTC treated as UT1 proxy by Astronomy Engine"


_REQUIRED_API = (
    "Time",
    "SunPosition",
    "EclipticGeoMoon",
    "GeoVector",
    "Ecliptic",
    "DeltaT_EspenakMeeus",
)
_REQUIRED_BODIES = (
    "Mercury",
    "Venus",
    "Mars",
    "Jupiter",
    "Saturn",
    "Uranus",
    "Neptune",
    "Pluto",
)


def validate_engine_runtime():
    """Raise a clear error when the installed engine lacks required symbols."""
    missing = [name for name in _REQUIRED_API if not hasattr(astronomy, name)]
    body_enum = getattr(astronomy, "Body", None)
    if body_enum is None:
        missing.append("Body")
    else:
        missing.extend(
            "Body." + name for name in _REQUIRED_BODIES
            if not hasattr(body_enum, name)
        )
    if missing:
        raise RuntimeError(
            "Astronomy Engine runtime is incompatible; missing API: "
            + ", ".join(missing)
        )
    return True


def engine_runtime_info():
    """Return auditable backend identity and calculation conventions."""
    validate_engine_runtime()
    try:
        installed_version = version(PACKAGE_NAME)
    except PackageNotFoundError:
        installed_version = "unknown"
    return {
        "backend": "Astronomy Engine",
        "package": PACKAGE_NAME,
        "version": installed_version,
        "declared_accuracy_arcsec": DECLARED_ACCURACY_ARCSEC,
        "coordinate_convention": COORDINATE_CONVENTION,
        "time_convention": TIME_CONVENTION,
        "supported_planets": list(_REQUIRED_BODIES),
        "jpl_de_kernel": False,
    }
