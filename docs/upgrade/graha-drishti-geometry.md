# Graha Drishti Geometry: implementation boundary

## Added primitives

The geometry layer accepts sidereal longitudes for the seven classical
planets and enumerates the seventh aspect for all planets, plus the commonly
used special aspects for Mars (fourth/eighth), Jupiter (fifth/ninth), and
Saturn (third/tenth). A separate filter applies a caller-declared maximum
angular deviation (orb).

## What this does not establish

- The selected aspect convention has not yet been independently reviewed
  against a named primary classical source.
- No classical fractional aspect-strength curve or orb policy is established.
- Natural/temporal benefic and malefic classification is not calculated.
- No signed Drik Bala or six-component Shadbala result is calculated.
- No independently sourced worked reference fixtures are included.

The geometry and filtering layers are foundations only. They must not be
presented in the app as completed Drik Bala. Formula completion requires
expert-reviewed convention selection, strength weighting, signed aggregation,
and independent numerical fixtures for all seven planets.
