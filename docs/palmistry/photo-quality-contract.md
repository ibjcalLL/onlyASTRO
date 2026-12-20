# Palm photo quality scoring contract

Quality diagnostics are screening signals, not recognition confidence. The report should expose independent dimensions:

- **Resolution:** pixel dimensions and configured minimum.
- **Sharpness:** blur/detail indicator and threshold version.
- **Exposure:** underexposed, usable, or overexposed.
- **Contrast:** low, moderate, or high.
- **Occlusion:** none, partial, substantial, or unknown when a reliable detector exists.
- **Framing:** palm fully visible, partial crop, or unknown when a reliable detector exists.

Every score must include its algorithm/version and threshold provenance. Do not combine dimensions into an unexplained “accuracy” percentage. Low-quality or uncertain images must trigger retake guidance or abstention, not a confident palm-line label. Validate thresholds across devices and capture conditions before release.