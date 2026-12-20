# JPL Horizons archived multi-body acceptance campaign

## Purpose

The repository already contains a manual multi-body capture workflow and an offline fixture validator. This document defines the evidence required before the workflow can be considered independently validated. Tooling existing is not equivalent to having completed a reference campaign.

## Required capture matrix

Capture the Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune and Pluto at no fewer than three separated epochs. The chosen epochs must span the intended production date range and include dates from distinct calendar years. Record the exact start, stop and step inputs.

Every capture must preserve and review:

- JPL Horizons API endpoint and versioned `signature.version`;
- target identity and target ID;
- centre and observer-table specification;
- quantity 31 and the exact coordinate/correction conventions;
- TT epoch labels and returned longitude/latitude units;
- raw response, parsed values and retrieval timestamp.

## Review sequence

1. Run `.github/workflows/jpl-horizons-capture.yml` manually with a deliberately bounded date range.
2. Download the capture artifact and inspect the raw JSON and generated report.
3. Confirm every fixture uses the same intended reference conventions. Do not compare apparent positions with geometric positions or mix reference planes/time scales.
4. Run `python tools/validate_jpl_horizons_suite.py --fixtures-dir <reviewed-fixture-directory> --report <report-path>` against the reviewed archive.
5. Investigate every failed body/epoch. Do not increase tolerance merely to make a fixture pass.
6. Commit only reviewed, reproducible fixtures with source, query and licensing/provenance notes.
7. Re-run the offline validator in CI and preserve its report as review evidence.

## Acceptance evidence

The campaign is accepted only when all supported physical bodies and selected epochs have archived, provenance-complete fixtures; each comparison has a documented per-body tolerance; all unexplained failures are resolved; and a reviewer can reproduce the aggregate report offline.

The currently documented approximately 60-arcsecond adapter threshold is an approximate one-arcminute comparison threshold. It is not a claim of arcsecond accuracy and must be revisited if the production ephemeris changes.

## Explicit limitations

This protocol does not itself capture JPL data, approve a production ephemeris, establish numerical accuracy, or certify lunar-node calculations. The current workflow is manually dispatched and does not auto-commit reference data. Until a real capture campaign is run and reviewed, independent multi-body validation remains outstanding.
