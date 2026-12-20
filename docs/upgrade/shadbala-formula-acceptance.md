# Shadbala formula and source acceptance gates

## Purpose

The Shadbala engine must distinguish calculated components from caller-supplied values and distinguish a complete component from an explicitly labelled approximation. A six-column total is not a complete Shadbala implementation when the six values are supplied externally.

## Required calculation coverage

### Sthana Bala

Verify all five subcomponents: Uchcha, Saptavargaja, Ojhayugma, Kendradi and Drekkana Bala. Saptavargaja requires validated placements and dignity/friendship classifications across the adopted seven Vargas. The source convention and each dignity weight must be versioned.

### Dig Bala

Calculate directional strength from the selected classical house/bhava convention and documented strongest points. An equal-house approximation must not be labelled as a validated bhava-madhya implementation.

### Kala Bala

Implement and validate the adopted subcomponents, including Natonnata, Paksha, Tribhaga, Varsha, Masa, Vara, Hora and Ayana Bala where required by the selected tradition. Document day/night boundaries, local apparent time assumptions and any tradition-specific variations.

### Cheshta Bala

Document the motion model and rules for each graha, including retrograde/direct states, speed extrema and special treatment of the Sun and Moon. Validate against an independent reference implementation or published worked examples.

### Naisargika Bala

Verify the fixed traditional values and units for the seven classical planets against the selected textual convention.

### Drik Bala

Implement aspect contributions using documented angular rules, benefic/malefic classifications and sign/house conventions. Validate exact aspect boundaries and aggregation signs.

## Common acceptance tests

- Formula-level examples with published or independently reviewed expected values.
- Boundary tests at exact exaltation/debilitation, house, aspect and motion-state transitions.
- Unit checks proving 60 virupas = 1 rupa and preventing double conversion.
- Rejection of missing, extra, non-finite and mixed-convention inputs.
- Traceability from every returned component to source convention, inputs and calculation method.
- End-to-end checks proving the total equals the sum of the six independently calculated components.

## Current status and guardrail

The current module includes a six-component aggregation ledger and several Sthana Bala subcomponents. Its own method notes state that the six totals are caller-supplied; the partial Sthana Bala path is explicitly incomplete, and some directional calculations are approximations. This workstream must not be marked 100% until all six component families are calculated, independently checked and integrated without hidden approximations.


## Strict Kala Bala provenance mode

The calculator assembly pipeline supports opt-in strict provenance validation via `assemble_kala_bala_calculations(..., require_provenance=True)`. In this mode every supplied factor must include non-empty `formula_id`, `source_reference` and `input_provenance` metadata. The chart-level Shadbala integration exposes the same gate as `require_kala_provenance=True`. The default remains backward-compatible for existing callers. These fields are caller declarations: passing the gate does not authenticate a source, establish source independence, or validate a traditional formula. Production acceptance still requires human source review and independent numerical fixtures.
