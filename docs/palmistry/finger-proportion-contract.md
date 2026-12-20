# Finger proportion measurement contract

Record finger-base and fingertip landmarks with coordinate provenance and visibility. Derive lengths only when both endpoints are visible and the palm orientation/scale transform is known. Store pixel length separately from normalized ratios; document the denominator and calibration assumptions.

Reject missing, occluded, non-finite or implausible coordinate pairs rather than silently substituting values. Ratios are descriptive image measurements only and must not be presented as validated personality or life predictors.