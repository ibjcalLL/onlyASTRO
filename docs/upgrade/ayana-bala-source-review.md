# Ayana Bala source review checklist

Use this checklist before adding a calculator or marking Ayana Bala complete.

## Source provenance
- [ ] Name the exact textual or school-specific convention.
- [ ] Record edition, translator/editor where relevant, chapter/section and page or stable URL.
- [ ] Assign each reference fixture a stable fixture ID.
- [ ] Assign a distinct `independent_source_id` only after reviewing whether the source is genuinely independent.
- [ ] Confirm at least two genuinely independent source lineages; two URLs reproducing the same table do not count as independent evidence.
- [ ] Record any disagreements between sources rather than silently blending them.

## Mathematical definition
- [ ] Define the coordinate frame and declination quantity.
- [ ] Define apparent/geometric, true/mean and epoch choices.
- [ ] Define the time scale and any required conversion.
- [ ] State the polarity rule separately for all seven classical planets.
- [ ] State the exact scaling, bounds, units and special handling for the Sun and Moon.
- [ ] Identify whether the convention is linear, piecewise or table-based, and cite its basis.

## Reference fixtures and tests
- [ ] Supply all seven planets for every fixture.
- [ ] Include zero, extrema, sign-change and near-boundary cases.
- [ ] Compare candidate outputs against each source fixture with a justified tolerance.
- [ ] Add deterministic tests for invalid values, missing planets and convention mismatch.
- [ ] Verify the same convention is retained through the Kala Bala pipeline.

## Approval boundary
A passing metadata contract means only that the declared evidence profile is structurally complete. It does not authenticate the source identifiers, prove independence, or validate the formula. Require documented expert review and independent numerical reproduction before enabling Ayana Bala in production. Until then, keep it missing in the eight-factor Kala Bala pipeline; never zero-fill it.
