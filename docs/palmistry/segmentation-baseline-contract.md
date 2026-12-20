# Palm segmentation baseline interface

## Purpose
Define a replaceable boundary between image intake and downstream landmark/line analysis. This contract does not assert that a trained segmentation model exists.

## Input
- normalized image reference or in-memory image;
- image width and height;
- preprocessing version;
- optional user-confirmed hand side.

## Output
- mask dimensions matching the normalized image;
- binary or explicitly documented probability mask;
- confidence in the range 0–1 when supplied;
- method identifier and version;
- status: `ok`, `uncertain`, `not_found`, or `unsupported`.

## Invariants
Reject mismatched dimensions, NaN/infinite values, malformed masks, and out-of-range confidence. Preserve an abstention state. Do not infer identity, health, or personal traits. A heuristic or placeholder must identify itself as such and must not be described as a trained model.