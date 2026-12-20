# Batch 2 PDF and Android release acceptance gate

## Purpose
Provide a final objective gate for PDF production, accessibility, export, and device acceptance.

## Exit criteria
- [ ] PDFs pass structural validation and independent-reader checks.
- [ ] Pagination is verified for short, typical, and stress-length reports.
- [ ] Bengali and Hindi shaping is reviewed in actual PDF and Android output.
- [ ] Metadata, reading order, and accessibility limitations are documented.
- [ ] Android screenshots cover report, history, and export flows across the device matrix.
- [ ] Export publication is atomic and cancellation/recovery are tested.
- [ ] Save/share uses supported Android URI and permission flows.
- [ ] Large-report performance and memory thresholds are measured.
- [ ] Failure injection confirms the in-app report remains available.
- [ ] CI, APK artifact, and physical-device acceptance evidence are attached.

## Release rule
Do not mark PDF or Android acceptance complete based solely on a successful build. Require rendered artifact inspection and device evidence.

## Programme completion
The programme is complete only when implementation PRs, CI, generated artifacts, and device acceptance evidence satisfy the above criteria.