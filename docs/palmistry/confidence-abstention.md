# Confidence calibration and abstention

Keep raw detector scores distinct from calibrated confidence. Record calibration method, dataset/split version, sample count and calibration date. Support abstention when image quality is insufficient, candidates conflict, the score is below a validated threshold, or the input is out of distribution.

Thresholds must be selected on validation data and evaluated on a separate test set. Report coverage, selective risk/error, calibration error and confidence intervals. If no representative labelled data exists, report confidence as uncalibrated and do not imply measured accuracy.