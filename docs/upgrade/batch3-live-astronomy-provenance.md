# Batch 3 — live astronomy provenance contract

Every chart calculation now exposes the raw apparent geocentric ecliptic-of-date coordinates used by its tropical chart layer, alongside runtime backend metadata. This makes the Astronomy evidence domain traceable to the actual chart calculation rather than reconstructing it from a separately supplied payload.

The chart retains distinct coordinate layers:
- Raw tropical astronomical coordinates with longitude and latitude.
- Western tropical longitudes derived from those same measurements.
- Vedic sidereal longitudes after subtracting the declared Lahiri IENA mean-polynomial ayanamsha.

The metadata states the installed Astronomy Engine package/version, declared accuracy, coordinate convention, UTC-as-UT1-proxy convention, and absence of a JPL DE kernel. The payload does not claim JPL-level precision or supply an external DUT1 correction. Raw astronomical measurements are not a separate symbolic prediction.
