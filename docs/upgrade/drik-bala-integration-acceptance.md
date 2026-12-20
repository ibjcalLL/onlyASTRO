# Drik Bala integration and acceptance boundary

## Shadbala integration

The signed Drik aggregation result can now be passed through
`calculate_shadbala_with_signed_drik`. The adapter replaces only the
`drik_bala` value in each of the seven planets' component inputs, then uses
the existing Shadbala ledger. Negative Drik Bala values are retained; other
Shadbala components continue to require non-negative values. The adapter
preserves each planet's aspect contributions and records that classification
and strength policy were supplied upstream.

## Reference acceptance gate

`evaluate_drik_bala_acceptance` requires a numerical comparison result for
every declared reference fixture and reports missing, extra or failed results.
A passing result means only that the supplied comparisons passed their
tolerances. It does not authenticate the cited texts, prove fixture
independence, or validate a classical formula.

## Still required before a classical-completion claim

- Identify and review a specific classical source and school-specific rules.
- Independently derive worked examples for all seven planets.
- Validate aspect type, orb, strength weighting, natural/temporal/contextual
  benefic-m malefic rules and any special-aspect fractional rules.
- Review the explicit virupa scale and unit conversion.
- Archive independent reference fixtures with provenance and expert sign-off.
- Run full repository tests and Android regression workflows.

Until these items are completed, label the feature as an explicit experimental
Drik policy/integration layer, not fully validated classical Drik Bala.
