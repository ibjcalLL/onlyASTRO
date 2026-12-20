# JyotiSangam comparative method implementation status

This document distinguishes implemented calculation logic from method names and
interpretive traditions. The app must not label a method complete merely because
it appears in a dashboard.

## Astrology

The current engine exposes these calculation layers:

1. Vedic sidereal natal positions and whole-sign house placement.
2. Western tropical natal positions.
3. KP-inspired Moon nakshatra star/sub-lord approximation (not a full KP cusp chart).
4. Jaimini-inspired seven Chara Karaka ranking (not full Jaimini astrology).
5. Vimshottari birth Mahadasha balance and sequence (not a full dated antardasha/pratyantardasha engine).
6. Vedic Navamsa (D9) sign division.
7. Western major planetary aspects with explicit angular orbs.
8. Parashari planetary aspects (graha drishti).
9. Basic planetary dignity: domicile, exaltation and fall.
10. Annual profection house count (calendar-year age approximation).
11. Numerology values included in the original chart payload.
12. Chinese zodiac year animal/element approximation.

The planetary ephemeris remains a low-precision educational approximation.
Precision-grade ephemerides, complete KP cusps and ruling planets, full Jaimini
Dasha systems, complete formula-validated Shadbala, Ashtakavarga,
divisional-chart families beyond D9, Tajika annual charts, and full dated
Vimshottari sub-periods are not yet implemented. The new layers do not remove
this limitation.

### Shadbala / Kala Bala implementation boundary

The repository has a six-component Shadbala aggregation layer and an eight-factor
Kala Bala ledger/pipeline. The pipeline validates supplied calculator outputs
and refuses to treat missing factors as zero. Varsha and Masa Bala primitives
score an explicitly supplied calendar lord; Vara, Hora and Tribhaga primitives
likewise require an upstream resolved lord. Natonnata requires upstream local
apparent solar time, and Paksha requires explicit planetary benefic/malefic
classification. These are integration primitives, not proof that calendar
resolution or every classical formula is complete.

The Shadbala chart entry point can consume the assembled Kala Bala pipeline,
and factor-level provenance is preserved when supplied. Ayana Bala remains
unimplemented: a machine-checkable evidence contract now requires a named
convention, coordinate and epoch definitions, planet-specific polarity,
scaling, and at least two sourced reference fixtures with two distinct
declared independent-source identifiers. Passing that contract does not
prove source authority, actual fixture independence, or formula correctness.
The implementation remains blocked pending expert review and independent
boundary/reference validation. An opt-in strict provenance gate now requires
formula ID, source reference and input provenance for every supplied factor;
these remain caller declarations and are not authenticated by the gate. A
structurally complete eight-factor ledger is not equivalent to a fully
validated six-component Shadbala calculation.

## Numerology

The engine exposes eight separately labelled lenses:

1. Pythagorean core (life path and expression).
2. Chaldean letter values and compound name total.
3. Indian Ank Jyotish (Moolank/Bhagyank layer).
4. Chinese Lo Shu date grid.
5. Hebrew Gematria (Latin-letter proxy only).
6. Greek Isopsephy (Latin-letter proxy only).
7. Extended Pythagorean values: soul urge, personality, birthday, attitude,
   maturity, pinnacles, challenges, personal year/month/day.
8. Birth weekday and traditional planetary weekday correspondence.

Latin-letter methods do not become native Bengali, Devanagari, Sanskrit,
Hebrew, or Greek calculations through transliteration by guesswork. Reviewed
script-specific transliteration and native alphabet systems remain future work.
Personal-cycle values record the reference date used.

## Palmistry

Six descriptive/traditional lenses are exposed, with expanded bilateral manual
observations for major-line quality, eight mount gradations, hand/finger
proportions, and five fingertip ridge-pattern categories. Optional palm-photo
analysis checks image dimensions, exposure, contrast, sharpness and crease-like
texture. It is an image-quality/feature-candidate aid, not a trained semantic
recognizer: it does not assign life/head/heart/fate line identities. Users must
confirm line labels and measurements. School-specific comparison lenses cover
Indian Hasta Samudrika, Western/Cheiro-influenced cheiromancy, Chinese Shou
Xiang, Benham-style descriptive analysis, and modern morphology, with their
limits displayed. Fingerprint pattern is manually selected; palm images do not
show sufficient fingertip ridge detail for reliable fingerprint classification.
No medical, lifespan, criminality, personality-diagnosis or guaranteed-event
inference is permitted.

## Comparative integration

Each domain contributes at most one vote for a shared theme. Multiple methods
inside one domain do not inflate cross-domain agreement. Agreement counts are
descriptive and are not probabilities, scientific confidence, or guarantees.
Missing or unsupported evidence must remain explicitly unknown.

## Required input contract

The requirements depend on the selected report scope; the standalone report
policy in `core/report_policy.py` is authoritative:

- Astrology, Overall Prediction and astrology-based integrated reports:
  name, date of birth, local birth time and named birthplace (resolved online).
- Numerology-only report: name and date of birth; birth time and birthplace
  are not required.
- Palmistry-only report: manually observed palm features; birth details and
  photographs are not required. Missing observations must remain unknown.
- Integrated reports that explicitly combine both hands: observations for
  each hand are required only where that report's UI says so.

Palm observations are not a substitute for a photograph or automated image
analysis. The user must only select features they can clearly observe.


## Five-year annual and monthly forecast

The forecast engine now generates five consecutive years starting with the next
calendar year by default (2027–2031 when run in 2026), with twelve monthly
planning entries per year (60 total). Tests can pin a start year for repeatable
results. Each annual summary includes a personal-year cycle and broad focus
areas. Monthly entries include personal-month numbers and practical prompts
for career, relationships, business, finance, study and travel.

Transit scoring uses the app's approximate planetary positions and simplified
house-based rules. It is a reflective planning aid, not a reliable event
prediction, auspicious-muhurta calculator or guarantee. Actual forecast years
advance automatically rather than remaining hard-coded.

## Yantra, mantra and prosperity guidance

The report surfaces up to three existing curated astrology remedy candidates,
with any supported numerology association clearly marked. It displays mantra
in Devanagari, Bengali and Roman transliteration with the stored meaning, and
adds low-cost devotional-use guidance. A prosperity action plan includes
practical career, budgeting, relationship and wellbeing steps. No palm-to-planet
remedy mapping is invented. Yantra/mantra recommendations are optional
traditional spiritual practices; the app must not promise that they solve
problems or guarantee prosperity.


## Saptavargaja provenance follow-up

The Saptavargaja scorer now has an opt-in provenance wrapper that records the declared convention, source reference and classification method for caller-supplied seven-varga dignity labels. The Shadbala Sthana integration can retain that provenance in its derived-component payload. This does not validate the underlying divisional placements or dignity resolver; independent reference fixtures and review remain required.
