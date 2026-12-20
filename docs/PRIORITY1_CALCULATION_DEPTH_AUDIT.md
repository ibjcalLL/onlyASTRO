# Priority 1 calculation-depth audit

This audit separates implemented calculation layers from complete traditional
systems. A dashboard label or passing contract test is not evidence that every
formula, convention, input resolver, and independent reference check is complete.

## Kundali

| Area | Current implementation boundary | Completion evidence still required |
|---|---|---|
| Planetary positions | Astronomy Engine adapter; mean lunar node; Lahiri mean ayanamsha conversion | Broader archived independent reference fixtures, frame/time-scale reconciliation, and Android runtime validation |
| Houses and cusps | Whole-sign houses plus separate house-system/Placidus/KP modules | End-to-end cusp calculations against independent fixtures across latitudes and boundary cases |
| Divisional charts | D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45 and D60 placements | Independent varga fixtures, dignity resolution and birth-time sensitivity validation |
| Vimshottari | Dasha sequence and birth balance are implemented; dated sub-period layers exist in dedicated modules | Validate full Mahadasha/Antardasha/Pratyantardasha boundary chains against independently sourced examples |
| Shadbala | Six-value aggregation exists; Sthana Bala can aggregate five subcomponents when seven-varga classifications are supplied; some other component primitives exist | Derive and validate all six components from chart, time, location and declared conventions; do not treat caller-supplied values as calculated |
| Yogas and interpretation | Selected yoga/house evidence modules | Rule coverage audit, source provenance, cancellation/exception rules and independently reviewed fixtures |

## Horoscope Matching

The app includes an Ashtakoota scoring table set and separate assessment modules
for selected Porutham and chart factors. The scoring implementation identifies
its selected table convention. This is not proof of universal coverage.

Required evidence:
- enumerate each implemented matching rule and its input dependencies;
- identify regional and lineage-specific variants, including rules that are
  intentionally not combined into one score;
- verify directional/counting conventions and boundary cases against
  independently sourced examples;
- ensure unavailable birth time, place, chart or convention data is reported
  as unknown rather than silently scored;
- retain per-rule provenance and explain disagreements between traditions.

## Reports and forecasts

The forecast engine uses the app's approximate ephemeris and reflective
whole-sign transit rules. It includes annual/monthly planning output and
selected sign-ingress events. Numerical root-finding precision must not be
confused with astronomical accuracy.

Required evidence:
- validate each forecast period and each of the 60 monthly entries;
- check that every displayed transit and dasha claim traces to calculated data;
- distinguish sampled monthly snapshots from exact event times;
- verify report scope, source data, language completeness and missing-input
  disclosures;
- validate PDF text shaping, pagination, embedded fonts and export integrity
  on Android devices, not only in host-side tests.

## Remedy catalogue

The current catalogue is a curated starter set, not an exhaustive inventory
of regional, lineage-specific or tantric forms. The three-language mantra
presentation and yantra descriptions require entry-level completeness checks.

Required evidence:
- inventory entries by tradition, deity, category and language;
- verify Sanskrit, Bengali script and Roman transliteration independently;
- attach traceable references and flag uncertain or variant readings;
- distinguish public devotional guidance from lineage-restricted procedures;
- avoid presenting original geometric study illustrations as authenticated
  ritual diagrams or promising guaranteed outcomes.

## Release gate

A domain may be marked complete only when its implementation, declared
conventions, source provenance, independent reference fixtures, error handling,
localization and Android acceptance evidence all pass. Tests that merely assert
the presence of an API or a non-empty result are supporting checks, not
calculation-depth proof.
