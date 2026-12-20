# Ayana Bala implementation acceptance

## Current status

Ayana Bala is a required eighth factor in the Kala Bala ledger, but this repository does not yet contain a validated calculator. The aggregation layer must continue to report Kala Bala as partial whenever `ayana_bala` is absent. Do not fill the factor with zero and do not infer it from an unlabelled declination value.

## Why a formula is not guessed

Classical implementations can differ in their treatment of declination, ecliptic versus equatorial coordinates, northern/southern motion, planet-specific polarity, and the reference convention used to scale strength. A generic linear mapping may be mathematically tidy but would not establish a correct traditional rule.

## Machine-checkable evidence profile

A proposed implementation must first pass `core.ayana_bala_contract.validate_ayana_bala_formula_profile`. The profile must declare:

- `convention_id`: stable identifier for the named school/textual convention.
- `source_reference`: traceable source details (edition, section/page or stable reference).
- `coordinate_definition`: coordinate frame, apparent/geometric choice and declination definition.
- `epoch_definition`: epoch and time-scale rule.
- `planet_polarity`: an explicit reviewed rule for each of the seven classical planets.
- `scaling_definition`: the exact mapping, bounds and treatment of special cases.
- `unit`: exactly `virupa`.
- `reference_fixtures`: at least two fixtures, each with a unique ID, source reference, distinct declared `independent_source_id` where independence is claimed, and expected values for all seven planets.

The contract validator checks completeness, numeric integrity and the presence of at least two distinct declared `independent_source_id` values. These identifiers are declarations only: the validator does not authenticate sources or establish that fixtures are genuinely independent, authoritative, or numerically correct. Those are human review responsibilities. `compare_ayana_bala_reference_result` provides a deterministic per-planet tolerance comparison after a candidate calculator exists.

## Required inputs before implementation

1. A named textual or school-specific convention and an explicit citation/reference table.
2. The coordinate definition and epoch for declination (including apparent/geometric and true/mean choices where relevant).
3. Planet-specific rule for which declination direction increases strength.
4. The exact scaling, bounds and units in virupas, including handling of the Sun and Moon.
5. At least two independently reviewed reference charts or tabulated examples, each with traceable source provenance and a distinct source identifier; reviewers must verify independence rather than trusting the identifier.
6. Boundary tests at zero declination, extrema, sign changes, and values just inside/outside accepted ranges.
7. End-to-end tests proving the result enters the Kala Bala pipeline only under the same convention as the other seven factors.

## Release gate

Until the above evidence exists, `assemble_kala_bala_calculations` must keep Ayana Bala in `missing_factors` and must not produce a complete eight-factor aggregate. This is an intentional correctness safeguard, not a completed Ayana Bala implementation.
