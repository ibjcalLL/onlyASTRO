# Palm mount landmark measurement contract

Represent traditional mount regions as geometric observation regions, not anatomical or diagnostic findings. Each region records a versioned polygon/mask, coordinate space, source landmarks, visibility, method and uncertainty.

Allow unavailable or partially visible regions. Reject non-finite/out-of-bounds coordinates and coordinate-space mismatches. Measurements such as area, centroid or relative prominence must state units, normalization and image transform. Do not infer personality, health or guaranteed outcomes from measurements.