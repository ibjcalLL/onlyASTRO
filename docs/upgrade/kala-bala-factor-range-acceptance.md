# Kala Bala factor range acceptance

## Strict input-range gate

Each of the eight Kala Bala factors is expressed in virupas. The strict factor
bounds option requires every supplied planet value for each factor to be in the
inclusive interval **0–60 virupas**. The gate is opt-in and does not change
existing callers by default.

- Factor pipeline: `assemble_kala_bala_calculations(..., require_factor_bounds=True)`
- Chart-level Shadbala: `calculate_shadbala_with_kala_calculations(..., require_kala_factor_bounds=True)`

The gate rejects values below zero or above 60 and applies to partial as well
as complete ledgers. It is a structural range check only: passing it does not
authenticate source references, establish the correctness of a formula, or
prove that a selected textual convention uses these bounds in every edge case.
Formula-level acceptance still requires reviewed source material and independent
worked-example fixtures.
