"""Transparent cross-domain synthesis for JyotiSangam.

Each domain casts at most one vote per theme. Repeated techniques inside a
tradition are not counted as independent evidence. Scores are counts of
tradition-domain agreement, never probabilities or scientific confidence.
"""
from collections import defaultdict

PLANET_THEMES = {
    "Sun": {"leadership", "visibility", "purpose"},
    "Moon": {"emotional_balance", "adaptability", "care"},
    "Mars": {"initiative", "courage", "conflict_management"},
    "Mercury": {"communication", "learning", "analysis"},
    "Jupiter": {"learning", "growth", "judgement"},
    "Venus": {"relationships", "harmony", "creativity"},
    "Saturn": {"discipline", "responsibility", "patience"},
}
NUMBER_LORDS = {1:"Sun", 2:"Moon", 3:"Jupiter", 4:"Rahu", 5:"Mercury",
                6:"Venus", 7:"Ketu", 8:"Saturn", 9:"Mars"}
NUMBER_THEME = {
    1: {"leadership", "initiative"}, 2: {"relationships", "adaptability"},
    3: {"learning", "growth"}, 4: {"discipline", "analysis"},
    5: {"communication", "adaptability"}, 6: {"relationships", "harmony"},
    7: {"learning", "reflection"}, 8: {"discipline", "responsibility"},
    9: {"courage", "initiative"},
}
PALM_THEME = {
    "hand_shape": {
        "Earth": {"discipline", "practical_planning"},
        "Air": {"communication", "learning"},
        "Fire": {"initiative", "creativity"},
        "Water": {"adaptability", "emotional_balance"},
    },
    "head_line": {
        "straight": {"analysis", "practical_planning"},
        "sloping": {"creativity", "reflection"},
        "long": {"analysis", "learning"},
        "short": {"decisiveness"},
        "joined_at_start": {"caution", "planning"},
    },
    "heart_line": {
        "curved": {"warmth", "relationships"},
        "straight": {"steadiness", "relationships"},
        "high": {"expressiveness"},
        "low": {"reserve"},
    },
    "fate_line": {
        "clear": {"direction", "discipline"},
        "faint": {"flexibility"},
        "fragmented": {"change_adaptation"},
        "absent": {"self_direction"},
    },
    "thumb": {
        "flexible": {"adaptability"},
        "firm": {"determination"},
        "wide_angle": {"openness"},
        "narrow_angle": {"caution"},
    },
    "fingers": {
        "long": {"detail_orientation", "analysis"},
        "short": {"decisiveness", "practical_planning"},
        "balanced": {"balance"},
    },
}
THEME_LABELS = {
    "leadership":"leadership and purpose", "visibility":"visibility",
    "purpose":"sense of purpose", "emotional_balance":"emotional balance",
    "adaptability":"adaptability", "care":"care and support",
    "initiative":"initiative", "courage":"courage",
    "conflict_management":"conflict management", "communication":"communication",
    "learning":"learning", "analysis":"analysis and reasoning",
    "growth":"growth", "judgement":"judgement", "relationships":"relationships",
    "harmony":"harmony", "creativity":"creativity", "discipline":"discipline",
    "responsibility":"responsibility", "patience":"patience",
    "practical_planning":"practical planning", "reflection":"reflection",
    "decisiveness":"decisiveness", "warmth":"warmth", "steadiness":"steadiness",
    "expressiveness":"expressiveness", "reserve":"reserve",
    "direction":"direction", "flexibility":"flexibility",
    "change_adaptation":"adapting to change", "self_direction":"self-direction",
    "determination":"determination", "openness":"openness", "caution":"caution",
    "detail_orientation":"attention to detail", "balance":"balance",
}

def _valid_number(value):
    return value if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 9 else None

def _astro_domain(chart):
    """Extract astrology themes defensively from partially trusted report inputs."""
    themes = set()
    evidence = []
    chart = chart if isinstance(chart, dict) else {}
    systems = chart.get("systems", {})
    systems = systems if isinstance(systems, dict) else {}
    rows = chart.get("strength_rows", [])
    rows = rows if isinstance(rows, (list, tuple)) else []
    for row in rows:
        if not isinstance(row, dict):
            continue
        planet = row.get("planet")
        score = row.get("score", 0)
        if not isinstance(score, (int, float)) or isinstance(score, bool):
            continue
        if planet in PLANET_THEMES and score > 0:
            themes.update(PLANET_THEMES[planet])
            evidence.append(f"{planet}: supportive placement in the app's simplified chart score")
    # Include the separately calculated system outputs without double counting:
    # they explain the evidence trail but do not add additional domain votes.
    if not evidence and systems:
        evidence.append("Astrology systems calculated; no positive simplified placement score")
    has_system_data = any(
        isinstance(payload, dict) and bool(payload)
        for payload in systems.values()
    )
    return themes, evidence, bool(evidence or has_system_data)

def _numerology_domain(numerology):
    """Extract one numerology-domain vote while ignoring malformed method payloads."""
    themes = set()
    evidence = []
    if not isinstance(numerology, dict) or not numerology:
        return themes, evidence, False
    candidates = []
    for method, key in (
        ("Pythagorean", "life_path"),
        ("Pythagorean", "expression"),
        ("Pythagorean Extended", "soul_urge"),
        ("Pythagorean Extended", "personality"),
        ("Pythagorean Extended", "birthday_number"),
        ("Pythagorean Extended", "attitude_number"),
        ("Pythagorean Extended", "maturity_number"),
        ("Pythagorean Extended", "personal_year"),
        ("Chaldean", "name_number"),
        ("Indian Ank Jyotish (birth-number layer)", "moolank"),
        ("Indian Ank Jyotish (birth-number layer)", "bhagyank"),
        ("Native Bengali numerology", "encoded_number"),
        ("Native Devanagari/Sanskrit numerology", "encoded_number"),
    ):
        method_values = numerology.get(method, {})
        if not isinstance(method_values, dict):
            continue
        value = _valid_number(method_values.get(key))
        if value is not None:
            candidates.append((method, key, value))
    for method, key, value in candidates:
        themes.update(NUMBER_THEME.get(value, set()))
        evidence.append(f"{method} {key}={value}")
    # Lo Shu numbers are used as an additional descriptive input, but do not
    # create a second vote for the numerology domain.
    grid_payload = numerology.get("Chinese Lo Shu Grid", {})
    grid = grid_payload.get("grid", {}) if isinstance(grid_payload, dict) else {}
    grid = grid if isinstance(grid, dict) else {}
    present = [int(k) for k, count in grid.items()
               if str(k).isdigit() and 1 <= int(k) <= 9
               and isinstance(count, (int, float)) and not isinstance(count, bool)
               and count > 0]
    for value in present:
        themes.update(NUMBER_THEME.get(value, set()))
    if present:
        evidence.append("Chinese Lo Shu present digits: " + ", ".join(map(str, sorted(present))))
    return themes, evidence, bool(candidates or present)

def _palm_domain(palms):
    themes = set()
    evidence = []
    if not isinstance(palms, dict):
        return themes, evidence, False
    for hand in ("left", "right"):
        observations = palms.get(hand) or {}
        if not isinstance(observations, dict):
            continue
        hand_themes = set()
        for feature, value in observations.items():
            if feature == "mounts":
                continue
            if value in (None, "", "not_observed", "unclear"):
                continue
            feature_values = PALM_THEME.get(feature, {})
            if isinstance(feature_values, dict) and isinstance(value, str):
                hand_themes.update(feature_values.get(value, set()))
        if hand_themes:
            themes.update(hand_themes)
            evidence.append(hand + " hand observations: " + ", ".join(sorted(hand_themes)))
    return themes, evidence, bool(themes)

def _astronomy_domain(chart):
    """Extract measured planetary coordinates without turning them into symbolism.

    Astronomy contributes calculation provenance and coordinate coverage only.
    It deliberately casts no interpretive theme vote; astrology remains the
    separate tradition that interprets the astronomical positions.
    """
    chart = chart if isinstance(chart, dict) else {}
    candidates = []
    astronomy_payload = chart.get("astronomy", {})
    if isinstance(astronomy_payload, dict):
        candidates.append(astronomy_payload.get("positions"))
    candidates.append(chart.get("astronomy_positions"))
    systems = chart.get("systems", {})
    if isinstance(systems, dict):
        for payload in systems.values():
            if isinstance(payload, dict):
                candidates.append(payload.get("positions"))

    positions = next((item for item in candidates
                      if isinstance(item, dict) and item), {})
    valid = {}
    for body, coordinates in positions.items():
        if not isinstance(body, str):
            continue
        if isinstance(coordinates, (int, float)) and not isinstance(coordinates, bool):
            longitude, latitude = coordinates, 0.0
        elif isinstance(coordinates, dict):
            longitude = coordinates.get("longitude_deg", coordinates.get("longitude"))
            latitude = coordinates.get("latitude_deg", coordinates.get("latitude", 0.0))
        else:
            continue
        if (isinstance(longitude, bool) or not isinstance(longitude, (int, float))
                or isinstance(latitude, bool) or not isinstance(latitude, (int, float))):
            continue
        if not (0.0 <= float(longitude) < 360.0 and -90.0 <= float(latitude) <= 90.0):
            continue
        valid[body] = {
            "longitude_deg": float(longitude),
            "latitude_deg": float(latitude),
        }
    metadata = chart.get("astronomy", {})
    metadata = metadata if isinstance(metadata, dict) else {}
    provenance = metadata.get("provenance") or metadata.get("backend")
    evidence = []
    if valid:
        evidence.append("Validated ecliptic coordinates for " + ", ".join(sorted(valid)))
    if isinstance(provenance, str) and provenance.strip():
        evidence.append("Astronomy provenance: " + provenance.strip()[:160])
    return set(), evidence, bool(valid), valid


def build_integrated_comparison(chart, numerology, palms):
    """Compare four domains; only interpretive traditions vote on themes."""
    domains = {}
    astronomy_themes, astronomy_evidence, astronomy_available, positions = _astronomy_domain(chart)
    domain_results = (
        ("Astronomy", (astronomy_themes, astronomy_evidence, astronomy_available)),
        ("Astrology", _astro_domain(chart)),
        ("Numerology", _numerology_domain(numerology)),
        ("Palmistry", _palm_domain(palms)),
    )
    for name, result in domain_results:
        themes, evidence, available = result
        domains[name] = {
            "available": available,
            "themes": sorted(themes),
            "evidence": evidence,
            "evidence_count": len(evidence),
            "theme_count": len(themes),
            "coverage_status": "available" if available else "missing",
        }
    domains["Astronomy"]["positions"] = positions
    votes = defaultdict(list)
    for domain, result in domains.items():
        if domain == "Astronomy":
            continue
        if result["available"]:
            for theme in set(result["themes"]):
                votes[theme].append(domain)
    ranked = sorted(votes.items(), key=lambda item: (-len(item[1]), item[0]))
    shared = [
        {"theme": theme, "label": THEME_LABELS.get(theme, theme.replace("_", " ")),
         "domains": sources, "agreement_count": len(sources)}
        for theme, sources in ranked if len(sources) >= 2
    ]
    unique = [
        {"theme": theme, "label": THEME_LABELS.get(theme, theme.replace("_", " ")),
         "domains": sources}
        for theme, sources in ranked if len(sources) == 1
    ]
    available_count = sum(1 for item in domains.values() if item["available"])
    tradition_count = sum(1 for name in ("Astrology", "Numerology", "Palmistry")
                          if domains[name]["available"])
    opposite_pairs = (
        ("discipline", "flexibility"),
        ("relationships", "reserve"),
        ("initiative", "caution"),
        ("leadership", "adaptability"),
        ("steadiness", "change_adaptation"),
    )
    theme_domains = {theme: sources for theme, sources in ranked}
    tensions = []
    for left, right in opposite_pairs:
        if left in theme_domains and right in theme_domains:
            tensions.append({
                "themes": [left, right],
                "labels": [THEME_LABELS.get(left, left), THEME_LABELS.get(right, right)],
                "domains": {left: theme_domains[left], right: theme_domains[right]},
                "note": "These themes can coexist in different contexts; this is a tension to explore, not a logical contradiction.",
            })
    shared_count = len(shared)
    if shared_count == 0:
        agreement_strength = "No cross-domain thematic overlap identified"
    elif any(item["agreement_count"] == 3 for item in shared):
        agreement_strength = "Three-tradition symbolic echo present"
    else:
        agreement_strength = "Two-tradition symbolic echo present"
    return {
        "domains": domains,
        "available_domains": available_count,
        "domain_coverage": {
            name: {
                "available": item["available"],
                "evidence_count": item["evidence_count"],
                "theme_count": item["theme_count"],
                "status": item["coverage_status"],
            }
            for name, item in domains.items()
        },
        "coverage": f"{available_count}/4 domains supplied usable evidence",
        "tradition_coverage": f"{tradition_count}/3 interpretive traditions supplied usable evidence",
        "shared_themes": shared,
        "single_domain_themes": unique,
        "tensions": tensions,
        "agreement_strength": agreement_strength,
        "agreement_rule": "A theme is cross-tradition only when at least two distinct interpretive traditions contain it. Astronomy contributes measured coordinates and provenance, not symbolic votes.",
        "temporal_scope": {
            "baseline": "Astronomy supplies coordinate measurements; astrology, numerology and palmistry provide traditional baseline reflections where relevant inputs exist.",
            "current_period": "No current-period conclusion is made unless a dated timing calculation is explicitly supplied by the relevant engine.",
            "future_period": "No future event or year-specific conclusion is inferred from static numerology or palm observations. A validated dated forecast engine is required.",
            "timing_data_available": False,
        },
        "limitations": [
            "Astronomical coordinates are measurements under a stated model and time/coordinate convention; they are not a prediction or symbolic interpretation.",
            "Traditional symbolic associations are interpretive, not scientifically validated predictions.",
            "The app's astrology placements and strength scores remain approximate; the report must identify the calculation method and avoid presenting simplified scores as measured certainty.",
            "Palm themes use only manually selected observations; no image recognition or health/lifespan inference is performed.",
            "Agreement counts are not probabilities, certainty scores, or guarantees.",
            "Astronomy and the interpretive traditions serve different roles; cross-tradition agreement is thematic comparison, not independent scientific corroboration.",
        ],
    }
    domains = {}
    for name, result in (
        ("Astrology", _astro_domain(chart)),
        ("Numerology", _numerology_domain(numerology)),
        ("Palmistry", _palm_domain(palms)),
    ):
        themes, evidence, available = result
        domains[name] = {
            "available": available,
            "themes": sorted(themes),
            "evidence": evidence,
            "evidence_count": len(evidence),
            "theme_count": len(themes),
            "coverage_status": "available" if available else "missing",
        }
    votes = defaultdict(list)
    for domain, result in domains.items():
        if result["available"]:
            for theme in set(result["themes"]):
                votes[theme].append(domain)
    ranked = sorted(votes.items(), key=lambda item: (-len(item[1]), item[0]))
    shared = [
        {"theme": theme, "label": THEME_LABELS.get(theme, theme.replace("_", " ")),
         "domains": sources, "agreement_count": len(sources)}
        for theme, sources in ranked if len(sources) >= 2
    ]
    unique = [
        {"theme": theme, "label": THEME_LABELS.get(theme, theme.replace("_", " ")),
         "domains": sources}
        for theme, sources in ranked if len(sources) == 1
    ]
    available_count = sum(1 for item in domains.values() if item["available"])
    # Report genuine cross-domain tensions instead of silently flattening them.
    opposite_pairs = (
        ("discipline", "flexibility"),
        ("relationships", "reserve"),
        ("initiative", "caution"),
        ("leadership", "adaptability"),
        ("steadiness", "change_adaptation"),
    )
    theme_domains = {theme: sources for theme, sources in ranked}
    tensions = []
    for left, right in opposite_pairs:
        if left in theme_domains and right in theme_domains:
            tensions.append({
                "themes": [left, right],
                "labels": [THEME_LABELS.get(left, left), THEME_LABELS.get(right, right)],
                "domains": {left: theme_domains[left], right: theme_domains[right]},
                "note": "These themes can coexist in different contexts; this is a tension to explore, not a logical contradiction.",
            })
    shared_count = len(shared)
    if shared_count == 0:
        agreement_strength = "No cross-domain thematic overlap identified"
    elif any(item["agreement_count"] == 3 for item in shared):
        agreement_strength = "Three-domain symbolic echo present"
    else:
        agreement_strength = "Two-domain symbolic echo present"
    return {
        "domains": domains,
        "available_domains": available_count,
        "domain_coverage": {
            name: {
                "available": item["available"],
                "evidence_count": item["evidence_count"],
                "theme_count": item["theme_count"],
                "status": item["coverage_status"],
            }
            for name, item in domains.items()
        },
        "coverage": f"{available_count}/3 domains supplied usable evidence",
        "shared_themes": shared,
        "single_domain_themes": unique,
        "tensions": tensions,
        "agreement_strength": agreement_strength,
        "agreement_rule": "A theme is cross-domain only when at least two distinct domains contain it. Multiple methods inside one domain count once.",
        "temporal_scope": {
            "baseline": "Astrology, numerology and palmistry outputs are presented as traditional baseline/personality reflections where the relevant inputs exist.",
            "current_period": "No current-period conclusion is made unless a dated timing calculation is explicitly supplied by the relevant engine.",
            "future_period": "No future event or year-specific conclusion is inferred from static numerology or palm observations. A validated dated forecast engine is required.",
            "timing_data_available": False,
        },
        "limitations": [
            "Traditional symbolic associations are interpretive, not scientifically validated predictions.",
            "The app's astrology placements and strength scores remain approximate; the report must identify the calculation method and avoid presenting simplified scores as measured certainty.",
            "Palm themes use only manually selected observations; no image recognition or health/lifespan inference is performed.",
            "Agreement counts are not probabilities, certainty scores, or guarantees.",
            "The three traditions use different inputs and interpretive rules; cross-domain agreement is thematic comparison, not independent scientific corroboration.",
        ],
    }
