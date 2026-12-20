# Numerology system coverage and verification limits

## Implemented calculation families

The repository currently contains Pythagorean and extended Pythagorean name calculations, Chaldean calculations, Indian birth-number calculations, Lo Shu grid logic, native Hebrew Gematria, Greek Isopsephy and Bengali/Devanagari Katapayadi encoding.

Implementation presence does not mean every historical variant is covered or independently verified. Each system must declare its exact convention, inputs, normalization, intermediate totals and known exclusions.

## Current acceptance requirements

- Independent worked examples for every supported convention.
- Explicit master-number and compound-number handling.
- Date-boundary and leap-day fixtures for date-derived calculations.
- Clear handling of blank names, mixed scripts and transliteration.
- Separate evidence for calculation rules and interpretive content.
- Report-level integration tests proving that calculated values and caveats reach the user interface and exports.

## Scientific and user-safety boundary

Numerology is a cultural and interpretive practice, not a scientifically validated predictive method. Reports must not present number interpretations as certain facts or as substitutes for professional medical, legal or financial judgement.
