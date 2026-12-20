# Large report performance and memory acceptance

## Scope
Set measurable responsiveness expectations for generating, displaying, and exporting long reports.

## Acceptance checks
- Long comparative and five-year reports do not freeze the UI thread during expensive work.
- Progress and cancellation states remain responsive.
- Memory use remains bounded during rendering and PDF export.
- Repeated generation/export does not cause unbounded retained memory or temporary files.
- Performance is measured on a documented lower-tier Android device as well as a representative current device.

## Required evidence
Repeatable timing and memory measurements for short, typical, and stress-length reports, with device/build metadata and regression thresholds.