# Automated palmistry recognition — completion gates

## Current baseline
Photo diagnostics assess image quality and return candidate crease-like regions for visual review. Named life, head, heart, fate or Sun line recognition is not established by this heuristic.

## Required acceptance gates
- [ ] Define consent, local-processing, retention and deletion behaviour for palm photographs.
- [ ] Build a representative, consented and labelled dataset covering skin tones, ages, hand sizes, lighting, camera types, orientations and poses.
- [ ] Define annotation standards and inter-annotator agreement for palm boundary, landmarks, mounts and named crease candidates.
- [ ] Implement hand/palm segmentation, orientation normalization and landmark localization before line classification.
- [ ] Train and evaluate models on subject-disjoint train/validation/test splits to prevent identity leakage.
- [ ] Report per-class precision, recall, F1, calibration and confidence intervals; include failure and abstention rates.
- [ ] Test robustness to blur, glare, shadows, jewellery, scars, partial crops and low-resolution images.
- [ ] Require human confirmation for uncertain line labels and preserve “unknown/not visible” states.
- [ ] Keep interpretations non-medical and non-deterministic; do not infer health, identity or guaranteed life events.

## Completion rule
No claim of automated named-line recognition until the model is validated on a held-out representative dataset and passes predeclared thresholds.