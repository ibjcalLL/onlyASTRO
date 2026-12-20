# Saptavargaja Bala provenance and integration

## Implemented boundary

The existing Saptavargaja scorer sums seven supplied dignity labels per classical planet using the configured BPHS-style virupa weights. It does not derive the seven divisional placements or determine friendship/dignity relationships.

## Provenance requirement

The new provenance wrapper requires:
- a named varga convention;
- a traceable textual/source reference;
- a description or identifier of the classification method.

It preserves these values with the seven-varga score and exposes the input boundary. The Shadbala Sthana integration wrapper carries the same metadata into the derived-component payload.

## What this does not establish

Non-empty provenance strings are traceability metadata, not proof of source authority or algorithmic correctness. Independent validation is still required for D2 Hora, D3 Drekkana, D7 Saptamsa, D9 Navamsa, D12 Dwadasamsa and D30 Trimsamsa placements, friendship tables, dignity labels, and school-specific exceptions. Do not describe the classification resolver as validated unless reference fixtures and independent review support that claim.

## Acceptance gates

- All seven planets and all seven vargas are present.
- Only recognized dignity labels are accepted.
- Metadata fields are non-empty and returned unchanged after trimming.
- Sthana Bala output preserves the Saptavargaja provenance.
- Missing or malformed classifications continue to fail closed.
