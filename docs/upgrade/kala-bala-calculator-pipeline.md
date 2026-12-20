# Kala Bala calculator pipeline

## Purpose

The calculator pipeline converts individual Bala calculator result objects into
one auditable eight-factor Kala Bala ledger. It is a validation and integration
layer; it does not add or change any classical Bala formula.

## Input contract

Pass a mapping keyed by one or more of the eight factor names:

- `natonnata_bala`
- `paksha_bala`
- `tribhaga_bala`
- `varsha_bala`
- `masa_bala`
- `vara_bala`
- `hora_bala`
- `ayana_bala`

Each calculator result must identify the expected component, a non-empty
convention label, and exactly seven classical planets with finite,
non-negative `virupas` values.

## Completeness behavior

- One or more valid factors produce a `partial` result until all eight exist.
- Missing factors are listed explicitly and are never silently replaced by zero.
- All supplied factors must use the same convention label.
- Only a complete eight-factor set is passed to `aggregate_kala_bala`.
- The aggregate remains an arithmetic sum of supplied calculator outputs; this
  pipeline does not prove that the underlying formulas match a particular
  classical text.

## Current limitations

Varsha Bala, Masa Bala and Ayana Bala calculators are not yet implemented in
the repository. A pipeline result cannot be complete until their calculator
outputs are available alongside the other five factors. Independent textual
and reference-chart validation remains required before Shadbala can be called
complete.
