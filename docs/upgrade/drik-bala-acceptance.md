# Drik Bala formula acceptance gates

## Implemented convention

JyotiSangam implements a documented, selectable convention identified as
`bphs_ch26_degree_curve_raman_1942_special_additions_quarter_pinda`:

- The six-piece degree-aspect curve from BPHS Chapter 26, verses 6–8.
- Raman's 1942 flat special additions for Mars (+15), Jupiter (+30) and
  Saturn (+45) within their respective aspect intervals.
- The signed Drishti Pinda is one quarter of the net benefic-minus-malefic
  aspect values, in virupas.
- The calculator evaluates all 42 ordered pairs among the seven classical
  planets; it applies no invented orb cutoff.
- Moon phase and Mercury association are explicit caller-supplied influence
  classifications, not guessed from incomplete chart context.

## Convention limitations and unresolved textual variants

BPHS Chapter 26, verses 9–12 has alternate planet-specific formulas for the
special aspects. BPHS Chapter 27, verse 19 also contains wording about
super-adding the entire Mercury and Jupiter aspect. Raman's worked-table
convention uses the quarter-Drishti-Pinda approach and does not add that
separate whole-aspect term. The implementation labels this convention
explicitly rather than claiming it is the only possible reading.

## Validation

Tests cover the six general angle intervals, special additions, boundary
inclusion/exclusion, signed aggregation and invalid inputs. The published
Raman Standard Horoscope is a candidate independent numerical fixture, but
its printed row values need transcription and reconciliation against the
original edition; a second independent worked chart and expert review remain
release gates.

## References

- BPHS, Chapter 26, verses 6–12 and Chapter 27, verse 19.
- B. V. Raman, *Graha and Bhava Balas* (1942), Chapter VIII.
- Worked example and textual-variant comparison:
  https://www.livepanditji.com/blog/drik-bala-aspect-strength-virupas-shadbala/
