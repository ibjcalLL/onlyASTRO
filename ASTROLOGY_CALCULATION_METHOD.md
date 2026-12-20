# JyotiSangam calculation methods and limits

## Planetary positions

The app obtains geocentric tropical ecliptic longitudes from Astronomy Engine. The adapter identifies the output frame in its module docstring and uses the mean lunar node for Rahu, with Ketu exactly opposite. The library is not a JPL DE kernel.

### Independent regression references

The test suite now compares all ten planetary longitudes and the mean lunar node at four epochs spanning 75 years against independent Swiss Ephemeris monthly tables (geocentric tropical, 0h UT): [January 1950](https://swissephemeris.com/ephemeris/1950/january), [January 1975](https://swissephemeris.com/ephemeris/1975/january), [January 2000](https://swissephemeris.com/ephemeris/2000/january) and [January 2025](https://swissephemeris.com/ephemeris/2025/january). Reference values are rounded to the nearest arcminute in the published tables; regression tolerance is 0.08° (4.8 arcminutes), wider than the source's rounding and the Astronomy Engine's approximately one-arcminute target. These checks are regression gates, not a substitute for a full JPL Horizons/Swiss Ephemeris validation sweep across all dates.

The adapter's mean-node model is explicit: Rahu is the polynomial mean ascending node and Ketu is exactly 180° opposite. It is not a true/osculating lunar node.

## Ascendant and local sidereal time

The tropical ascendant uses the IAU 1982 Greenwich mean sidereal-time expression, including its cubic term, with UTC treated as the UT1 approximation. Mean obliquity is evaluated with the IAU 2006 fifth-order polynomial using TT; UTC-to-TT uses Astronomy Engine's Espenak–Meeus Delta-T model. Latitude is no longer silently clipped to 66 degrees; geographic poles are rejected because the local horizon geometry is singular there. For high-precision work, replace the UTC≈UT1 approximation with observed IERS UT1−UTC data.

## Lahiri mean ayanamsha

The current sidereal conversion uses the published Indian Ephemeris and Nautical Almanac mean polynomial:

\`A = 22° 27′ 37.65″ + 5025.75″ T + 1.11″ T²\`

where \`T = (JD − 2415020.0) / 36525\`. The result is in arcseconds before conversion to degrees. This is explicitly a **mean** ayanamsha; date-specific nutation is not added. True Lahiri variants and other Lahiri definitions differ. The report labels this model instead of calling it a universal or true ayanamsha.

Reference: Swiss Ephemeris documentation, discussion of the Indian Ephemeris and Nautical Almanac mean ayanamsha formula and differences between Lahiri definitions:
- https://www.astro.com/swisseph/swisseph3.pdf
- https://www.astro.com/swisseph/swisseph.htm

## Sidereal transit ingress events and forecast synthesis

The forecast engine retains monthly whole-sign snapshots on the 15th at 12:00 UTC, and now also searches direct and retrograde sign ingresses for Jupiter, Saturn and Mars. It brackets positions daily in the same Lahiri IENA mean sidereal frame, then bisects each detected 30-degree boundary crossing to a one-second numerical interval. The output time is UTC and is a root of this app's ephemeris model; the one-second search interval is not a claim of one-second astronomical accuracy. Other ayanamsa variants and ephemeris models can shift the event time.

Regression checks include Saturn's 2025 sidereal Aquarius-to-Pisces ingress and Jupiter's retrograde Cancer-to-Gemini re-entry, compared with published Swiss-Ephemeris-derived event tables: [AstroNode 2025 sidereal ingress calendar](https://www.astronode.dev/data/ephemeris/2025). The tolerance is intentionally broader than the root-finding interval to account for differences between the IENA mean polynomial and other Lahiri implementations.

Five-year outlooks now show, for each year, the Dasha/Antardasha periods overlapping that year, major Jupiter/Saturn/Mars sign ingresses, the strongest broad planning themes from monthly snapshots, and practical actions matched to those themes. These are traditional reflective prompts, not guaranteed life events, probabilities, or auspicious-muhurta calculations.

## Vimshottari Dasha

The timeline uses the 120-year lord cycle (Ketu 7, Venus 20, Sun 6, Moon 10, Mars 7, Rahu 18, Jupiter 16, Saturn 19, Mercury 17). Birth balance is derived from the Moon's fractional progress through its nakshatra. Mahadasha and Antardasha boundaries are returned as UTC ISO timestamps. Conversion uses 365.2425 days per dasha year. Other year-length conventions and birth-time/ayanamsha differences can shift boundaries. These are traditional timing calculations, not validated event predictions.

## Transits

Transit positions are converted from tropical to the same Lahiri mean sidereal frame before whole-sign houses are calculated against the natal sidereal ascendant. Monthly planning reports sample the 15th at 12:00 UTC and expose the sample date and Jupiter/Saturn/Mars houses. This is not an exact ingress or muhurta service. Sign-aspect offsets are listed as Parashari-style traditional aspects, not measured causal effects.

## Numerology guidance

The report maps selected 1–9 core numbers to the app's Indian Ank Jyotish graha correspondence and then to existing curated mantra/yantra entries. Practitioner sources document this convention but also note variations, particularly for 4/Rahu and 7/Ketu:
- https://udyogjyotish.com/en/numerology
- https://iskconraichur.com/indian-numerology/

If a mapped graha has no curated mantra/yantra entry, the report explicitly says so and does not invent one. No gemstones, expensive rituals or guaranteed outcomes are prescribed.

## Palmistry guidance

Palm features are manually entered observations. They generate practical reflection prompts from the existing descriptive theme map. No universal ritual remedy is assigned to a palm feature; the app does not infer remedies, health, lifespan, marriage dates or events from palm photographs or observations.

## Interpretation boundaries

Astrology, numerology and palmistry are traditional symbolic systems and are not scientifically validated prediction methods. Cross-domain agreement is not probability or independent scientific corroboration. Use practical evidence, consent and qualified professional advice for consequential decisions.


## Jaimini and divisional chart expansion (implementation branch)

The Jaimini engine now exposes both seven- and eight-Chara-Karaka rankings (with Rahu's degree measured in reverse for the eight-karaka scheme), Jaimini rashi aspects, occupancy-based argala/virodhargala and a named odd/even-sign Chara Dasha convention. The app returns the seven/eight-karaka alternatives because traditions differ. The Chara Dasha sequence is a stated common convention; sign-to-lord durations are counted inclusively, with a same-sign lord giving 12 years. This is not a claim that all Jaimini lineages use identical direction and duration rules. Full sutra interpretation, arudha padas, yogadas, special lagnas and lineage-specific dasha alternatives remain separate work.

The divisional-chart engine calculates sign placements for D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45 and D60. D30 uses the classical unequal 5/5/8/7/5-degree segments and their even-sign counterpart. D40 and D60 use Aries as the odd-sign origin and Libra as the even-sign origin. Varga dignity, varga strength and interpretation are not inferred by this placement layer. The D9 report and the D9 entry in the full varga table now share one calculation implementation. D60 is highly sensitive to birth-time error.

## Precision and validation boundary

The existing ephemeris remains Astronomy Engine, not a JPL DE kernel. Existing regression fixtures are independent Swiss-Ephemeris-derived references at selected epochs; they are not JPL Horizons observations. A genuine JPL Horizons validation layer requires archived, reproducible Horizons query parameters and reference vectors (time scale, observer centre, coordinate frame, apparent/astrometric correction, and output precision) for a documented epoch set. No synthetic values are labelled JPL data.

The current KP layer still uses equal-house cusps and an approximate mean lunar node. It is not yet a complete Placidus KP cuspal engine. A complete KP implementation additionally requires validated cusp longitudes, cusp sub-lords, ruling-planet rules and a fully traceable significator hierarchy. Those must not be silently represented as completed by the current equal-house output.

Shadbala and Ashtakavarga are not claimed complete by this branch. Their full traditional implementations require independently tested component tables, time-strength conventions, bindu rules and chart-level regression fixtures. No partial score should be labelled full Shadbala or Sarvashtakavarga.
