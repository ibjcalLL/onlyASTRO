# Indic legacy codec integration status

The adapter in `core.indic_legacy_codec` deliberately requires a supplied,
audited, reversible mapping table. It does not claim to implement ISCII-1991,
Windows Bengali ANSI/Bijoy, or any proprietary font encoding. Inventing byte
positions would corrupt user documents.

The next codec-specific PR must add a versioned table sourced from the relevant
standard/vendor documentation and checked against independent reference vectors.
ISCII script selection/ATR behavior and Bengali legacy font encodings must be
treated as distinct formats. Lossy mappings must be explicit and must never be
used by the default report-export path.
