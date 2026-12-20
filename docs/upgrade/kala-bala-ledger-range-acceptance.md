# Kala Bala ledger range acceptance

The direct eight-factor aggregator and the individual-calculator pipeline both
support opt-in strict bounds. When enabled, every one of the eight factor
values for each of the seven classical planets must lie in the inclusive
0–60 virupa interval. Therefore, the mathematical maximum of the eight-factor
sum under this gate is 480 virupas (8 × 60).

- Direct aggregation: `aggregate_kala_bala(..., require_factor_bounds=True)`
- Calculator pipeline: `assemble_kala_bala_calculations(..., require_factor_bounds=True)`

The option defaults to false to preserve existing callers. This is a numeric
range constraint, not an assertion that all source traditions or formula
variants have identical operational bounds. It does not validate formula
derivation or authenticate provenance.
