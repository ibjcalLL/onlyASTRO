# Report mode generation acceptance matrix

## Scope
Verify that each user-visible report mode resolves to the correct generator and does not silently substitute another report.

## Required modes
- Overall Prediction
- Details Report
- Yearly Predictions — current year
- Monthly Prediction — current year
- Advanced Forecast — next five years
- Traditional Remedies & Guidance

## Acceptance checks
- The selected value, not button decoration or stale UI text, controls generation.
- Every mode has a documented input contract and output section order.
- A generation failure is visible and does not display a stale prior report as the new result.
- Switching modes resets incompatible filters and preserves compatible user inputs.
- Repeated generation with identical inputs is deterministic where the underlying calculation is deterministic.

## Evidence required
Automated selector-to-generator tests, report output snapshots for English/Bengali/Hindi, and Android screenshots for each mode.

## Current boundary
Existing selector and hierarchy tests cover several UI contracts. This document is an acceptance matrix, not evidence that every mode has passed end-to-end device testing.