# Jaimini and divisional-chart acceptance gates

## Jaimini calculation coverage

### Chara Karakas

Validate both seven-karaka and eight-karaka schemes against reviewed references. Test Rahu's reverse-degree convention, ties, exact sign boundaries, missing planets and stable tie-break ordering. The selected scheme must be visible in report metadata.

### Rashi aspects and Argala

Validate movable/fixed/dual sign aspect relationships and all Argala/virodhargala intervention pairs. Test every sign, exact sign index boundaries and invalid input types. Expected outputs must come from the documented Jaimini convention.

### Chara Dasha

Validate starting sign, direction, inclusive sign-to-lord counting, same-sign lord duration, reverse sequences and all duration edge cases. Calendar anchoring must preserve contiguous, non-overlapping periods and explicitly state the adopted year length. Compare full timelines against independently reviewed examples.

## Divisional-chart coverage

For each supported Varga, validate the mathematical segment size, starting-sign rule, parity rule and exact boundary behaviour. Include:

- D1 and D9 sign transitions;
- D30 unequal segments and odd/even sign origins;
- D40 and D60 odd/even origin rules;
- every supported Varga at 0°, each internal boundary, immediately below and above each boundary, and 360° wraparound.

The source convention must be recorded because divisional-chart rules can vary between traditions. A test fixture must not silently combine incompatible conventions.

## Integration and sensitivity

Verify that the Jaimini engine receives the same normalized sidereal longitudes and birth-time provenance as the rest of the application. Run birth-time perturbation tests to identify when Ascendant, Vargas, karakas or Dasha start sign changes. Reports must distinguish stable results from time-sensitive results.

## Release gate

Jaimini and divisional calculations are accepted only when formula-level examples and boundary matrices pass, selected textual conventions are documented, and end-to-end outputs are reproducible. The existence of calculation functions or unit tests alone is not sufficient to claim complete traditional coverage.

## Current status

The repository contains Jaimini karaka, aspect, Argala and Chara Dasha functions, plus sixteen supported divisional charts. Existing tests cover several representative examples. Independent source-reviewed reference matrices and exhaustive boundary coverage remain necessary before a 100% completion claim.
