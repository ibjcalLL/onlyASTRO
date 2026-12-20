# Repository integrity and regression testing — completion gates

## Current baseline
CI includes source-integrity checks for unresolved conflict markers, Python syntax, duplicate definitions and duplicate literal dictionary keys. Unit tests cover major engines and UI foundations.

## Required acceptance gates
- [ ] Run the source-integrity audit against every tracked text file on the exact merge candidate.
- [ ] Verify Python syntax and import smoke tests for every package/module on supported Python and Android build environments.
- [ ] Run the full test suite with a recorded command, commit SHA, test count, failures and duration.
- [ ] Add coverage thresholds for critical calculation and validation modules, with justified exclusions.
- [ ] Run dependency vulnerability and licence checks; review all new dependencies.
- [ ] Add property-based and boundary tests for date/time, coordinates, longitudes, Unicode and malformed user input.
- [ ] Verify no secrets, signing material, personal birth data or generated reports are committed.
- [ ] Test Android startup and representative end-to-end flows from clean install through export.
- [ ] Preserve CI logs and release artifacts for every candidate.

## Completion rule
Do not use “100%” to mean only that the test command passed. Require all required checks green, no known critical defects, and a reviewed coverage report.