# Indic legacy codec integration status

The adapter requires an audited, injective, reversible mapping table. ASCII
bytes are identity-mapped and cannot be overridden. Mapping values must be
single NFC Unicode scalar values. Decoding rejects a byte sequence if adjacent
mappings would compose under NFC, rather than silently changing its decoded
text and breaking round trips.

This adapter does not itself implement ISCII-1991, Windows Bengali ANSI,
Bijoy or proprietary font encodings. Each format needs a separately versioned
mapping/decoder sourced from authoritative documentation and checked against
independent reference vectors. ISCII script-selection/ATR behavior and Bengali
legacy font encodings are distinct formats. Lossy mappings must be explicit
and must never be used by the default report-export path.
