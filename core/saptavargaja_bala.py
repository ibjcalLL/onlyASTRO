"""Auditable Saptavargaja Bala aggregation from seven classified Vargas.

This module deliberately accepts the dignity classification for each varga
rather than inventing divisional placements or friendship calculations.
"""
VARGAS = ("rasi", "hora", "drekkana", "saptamsa", "navamsa", "dvadasamsa", "trimsamsa")
DIGNITY_VIRUPAS = {
    "moolatrikona": 45.0,
    "own": 30.0,
    "great_friend": 20.0,
    "friend": 15.0,
    "neutral": 10.0,
    "enemy": 4.0,
    "great_enemy": 2.0,
}
CLASSICAL_PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def calculate_saptavargaja_bala(classifications):
    """Sum seven BPHS dignity scores for each classical planet.

    Input shape: {planet: {varga: dignity_label, ...}, ...}. All seven
    vargas and all seven classical planets are required. Friendship/dignity
    labels must be determined by a separately validated relationship engine.
    """
    if not isinstance(classifications, dict):
        raise TypeError("classifications must be a mapping.")
    missing_planets = sorted(set(CLASSICAL_PLANETS) - set(classifications))
    extra_planets = sorted(set(classifications) - set(CLASSICAL_PLANETS))
    if missing_planets or extra_planets:
        details = []
        if missing_planets:
            details.append("missing planets: " + ", ".join(missing_planets))
        if extra_planets:
            details.append("unsupported planets: " + ", ".join(extra_planets))
        raise ValueError("; ".join(details))

    planets = {}
    for planet in CLASSICAL_PLANETS:
        rows = classifications[planet]
        if not isinstance(rows, dict):
            raise TypeError(f"{planet} varga classifications must be a mapping.")
        missing = sorted(set(VARGAS) - set(rows))
        extra = sorted(set(rows) - set(VARGAS))
        if missing or extra:
            details = []
            if missing:
                details.append("missing vargas: " + ", ".join(missing))
            if extra:
                details.append("unsupported vargas: " + ", ".join(extra))
            raise ValueError(f"{planet}: " + "; ".join(details))
        scores = {}
        for varga in VARGAS:
            label = rows[varga]
            if not isinstance(label, str):
                raise TypeError(f"{planet} {varga} dignity label must be text.")
            if label not in DIGNITY_VIRUPAS:
                raise ValueError(
                    f"{planet} {varga} dignity must be one of "
                    + ", ".join(DIGNITY_VIRUPAS)
                )
            scores[varga] = DIGNITY_VIRUPAS[label]
        total = sum(scores.values())
        planets[planet] = {
            "varga_dignity": dict(rows),
            "varga_virupas": scores,
            "total_virupas": round(total, 4),
            "total_rupas": round(total / 60.0, 4),
            "maximum_virupas": 315.0,
        }
    return {
        "component": "Saptavargaja Bala",
        "status": "classified_input_aggregation",
        "vargas": list(VARGAS),
        "unit": "virupa (60 virupas = 1 rupa)",
        "planets": planets,
        "method_note": (
            "Uses the BPHS dignity scale: Moolatrikona 45, own 30, great friend "
            "20, friend 15, neutral 10, enemy 4 and great enemy 2 virupas per "
            "varga. The seven dignity labels are supplied by the caller; this "
            "module does not calculate divisional charts or planetary friendships."
        ),
    }
