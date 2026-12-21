# Batch 3 — Astronomy evidence integration

## Scope
- Represent Astronomy as a separate evidence domain alongside Astrology, Numerology and Palmistry.
- Accept only bounded ecliptic longitude/latitude coordinate records.
- Preserve available backend provenance as descriptive metadata.
- Keep Astronomy out of symbolic theme voting. Astrology remains the interpretive tradition; raw astronomical measurements must not be counted as an independent symbolic confirmation.

## Acceptance
- Four-domain evidence coverage reports Astronomy, Astrology, Numerology and Palmistry separately.
- Interpretive agreement is calculated only across the three traditions.
- Invalid, non-finite and out-of-range coordinates do not create Astronomy coverage.
- Missing domains remain explicitly missing; no synthetic data is inserted.

## Limitations
This bridge validates input shape and bounds, not ephemeris accuracy. Numerical accuracy requires separately versioned independent reference fixtures, coordinate/time conventions and reviewed residuals.
