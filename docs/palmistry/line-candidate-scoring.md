# Major palm-line candidate scoring contract

Define candidate scoring separately for life, head, heart, fate, sun and mercury lines. A candidate includes a polyline, supporting image-region reference, continuity/contrast features, method version and score in [0,1].

Scores are candidate-ranking signals, not probabilities or reading accuracy. The interface must support not_found and uncertain outcomes, multiple candidates, partial visibility and occlusion. No deterministic life-event claims may be derived from a geometric score. Validate with held-out, subject-independent annotations before exposing scores as calibrated confidence.