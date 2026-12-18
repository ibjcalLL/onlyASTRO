# Comparative numerology and bilateral palm observations

This module adds six separately labelled numerology lenses and six separately
labelled palmistry/descriptive lenses. It is a calculation and data-validation
foundation, not a promise that every tradition is scientifically validated.

## Numerology scope
- Pythagorean: birth-date life path and Latin-letter expression.
- Chaldean: traditional 1–8 letter grouping.
- Indian Ank Jyotish: simplified Moolank/Bhagyank layer.
- Chinese Lo Shu: birth-date digit grid (zeros omitted).
- Hebrew Gematria: explicitly marked Latin-letter proxy, not Hebrew-language gematria.
- Greek Isopsephy: explicitly marked Latin-letter proxy, not Greek-language isopsephy.

Name-based outputs currently require Latin letters. Bengali, Devanagari, Sanskrit,
and other scripts need explicit, reviewed transliteration tables before those
outputs can be described as native-script calculations.

## Palmistry scope
Left and right hand observations are validated independently. Six named lenses
are returned, but their traditional meanings are not fabricated from birth data.
The current module accepts structured observations; image upload, on-device
image processing, and a full interpretation catalogue remain separate work.
Modern hand morphology is descriptive, not a prediction method.

Never infer health, lifespan, criminality, character defects, or guaranteed
future events from palm photographs or lines. Do not use palm data for
high-stakes decisions. Photos should be optional, consent-based, locally
processed where feasible, and deleted unless the user explicitly saves them.


## Comparative combined integrated analysis

The unified report now calls `core.integrated_engine.build_integrated_comparison`.
It groups symbolic themes from the Astrology, Numerology, and manually observed
Palmistry domains. Each domain contributes at most one vote for a theme:
multiple related techniques within Astrology or Numerology cannot inflate the
cross-domain count. A theme is labelled shared only when at least two distinct
domains contain it.

The report exposes:
- usable evidence coverage (0–3 domains);
- shared themes and the domains that support each;
- single-domain themes that are not cross-confirmed;
- a domain-by-domain evidence trail; and
- explicit interpretation and calculation limitations.

These agreement counts are descriptive comparison, not probabilities,
scientific confidence, or guarantees. The Astrology engine currently uses
approximate planetary positions and simplified strength rules; the integration
layer does not make those calculations more astronomically accurate. The
traditional symbol mappings are transparent interpretive conventions and
should be reviewed by qualified practitioners before being presented as
authoritative doctrine.
