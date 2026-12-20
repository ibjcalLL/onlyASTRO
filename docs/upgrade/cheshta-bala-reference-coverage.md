# Cheshta Bala reference-coverage gate

The optional `reference_coverage` profile field adds a stricter declared
coverage gate to the existing formula evidence profile. It requires all seven
classical planets across five case groups: direct, stationary, retrograde,
boundary and representative. At least two distinct `independent_source_id`
labels must be supplied.

Each record includes a unique fixture ID, source reference, declared source
identifier, case label and covered planets. When this field is present,
incomplete coverage causes formula-profile validation to fail. Existing
profiles without the optional field remain compatible.

**This is a metadata and coverage gate, not source verification.** It cannot
establish that sources are genuinely independent, authoritative or correct.
It does not implement the Cheshta Bala formula or calculate planetary motion.
Real worked examples and expert review remain necessary.
