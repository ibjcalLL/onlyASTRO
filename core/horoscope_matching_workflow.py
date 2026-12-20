"""Presentation helpers for the Horoscope Matching dashboard."""

import math


def format_ashtakoota_summary(result, manglik=None, rajju=None, vedha=None, mahendra=None, stree_deergha=None, seventh_navamsa=None):
    """Format validated Ashtakoota output for the on-device matching view."""
    if not isinstance(result, dict) or result.get("system") != "Ashtakoota / Guna Milan":
        raise ValueError("A valid Ashtakoota result is required.")
    kootas = result.get("kootas")
    if not isinstance(kootas, list) or len(kootas) != 8:
        raise ValueError("The matching result must contain all eight Koota factors.")
    if any(not isinstance(item, dict) or not str(item.get("name", "")).strip() for item in kootas):
        raise ValueError("A Koota entry is incomplete.")
    try:
        maxima = [float(item["maximum"]) for item in kootas]
        scores = [float(item.get("points", 0)) for item in kootas]
        total = float(result["total_points"])
    except (KeyError, TypeError, ValueError, OverflowError):
        raise ValueError("Koota scores and maximums must be valid numbers.") from None
    if (not all(math.isfinite(value) for value in maxima + scores + [total])
            or any(value <= 0 for value in maxima)
            or any(score < 0 or score > maximum for score, maximum in zip(scores, maxima))
            or not math.isclose(sum(maxima), 36.0)
            or not math.isclose(sum(scores), total)
            or not 0 <= total <= 36):
        raise ValueError("The Ashtakoota scores must be finite, internally consistent, and within the valid 0–36 range.")

    def display(value):
        if isinstance(value, dict):
            return ", ".join(f"{key.replace('_', ' ')}: {display(item)}" for key, item in value.items())
        if isinstance(value, bool):
            return "Yes" if value else "No"
        return str(value)

    lines = [
        "ASHTAKOOTA / GUNA MILAN",
        f"TOTAL SCORE: {total:g} / 36",
        f"Traditional reference threshold: {result.get('traditional_minimum_reference', 18)} / 36 (not a pass/fail decision)",
        "",
        "INDIVIDUAL KOOTA SCORES",
        "Factor | Bride | Groom | Points",
    ]
    for item in kootas:
        lines.append(
            f"{item['name']} | {display(item.get('bride', '—'))} | "
            f"{display(item.get('groom', '—'))} | "
            f"{float(item.get('points', 0)):g}/{float(item.get('maximum', 0)):g}"
        )
        if item.get("explanation"):
            lines.append("  " + str(item["explanation"]))
    lines.extend(["", "SELECTED TABLE CONVENTION", str(result.get("table_convention", "Not specified"))])
    exceptions = result.get("exceptions_to_review") or []
    lines.extend(["", "TRADITIONAL EXCEPTIONS TO REVIEW"])
    lines.extend(("- " + str(item) for item in exceptions) if exceptions else ["None flagged by this calculation."])
    lines.extend([
        "",
        "IMPORTANT LIMITATIONS",
        *("- " + str(item) for item in result.get("limitations", [])),
        "",
        "This is a traditional cultural matching calculation, not a scientifically validated prediction of relationship success. Do not use the score alone to decide whether to marry.",
    ])
    if manglik is not None:
        if not isinstance(manglik, dict) or manglik.get("system") != "Manglik / Kuja placement assessment":
            raise ValueError("A valid Manglik / Kuja assessment is required.")
        lines.extend(["", "MANGLIK / KUJA PLACEMENT REVIEW"])
        for role in ("bride", "groom"):
            lines.append(role.title() + ":")
            for item in manglik[role]["placements"]:
                status = "traditional flagged house" if item["flagged_house"] else "not a flagged house"
                lines.append(f"  From {item['reference']}: Mars in {item['mars_sign']}, house {item['house']} — {status}")
        lines.append("Both charts show a Lagna-based indication: " + ("Yes" if manglik["both_lagna_flagged"] else "No"))
        lines.append("Exactly one chart shows a Lagna-based indication: " + ("Yes" if manglik["one_lagna_flagged"] else "No"))
        for role in ("bride", "groom"):
            notes = manglik[role].get("dignity_observations") or []
            lines.extend((role.title() + " observation: " + str(note) for note in notes))
        lines.append(manglik.get("note", "Review lineage-specific rules."))
        lines.append("No cancellation or marriage outcome is inferred from this checklist.")
        lines.extend("- " + str(item) for item in manglik["bride"]["limitations"])
    if rajju is not None:
        if not isinstance(rajju, dict) or rajju.get("system") != "Rajju Porutham":
            raise ValueError("A valid Rajju Porutham assessment is required.")
        lines.extend([
            "",
            "RAJJU PORUTHAM",
            "Selected convention: " + str(rajju.get("convention", "Not specified")),
            "Bride: " + str(rajju["bride"]["nakshatra"]) + " — " + str(rajju["bride"]["rajju"]) + " (" + str(rajju["bride"]["body_part"]) + ")",
            "Groom: " + str(rajju["groom"]["nakshatra"]) + " — " + str(rajju["groom"]["rajju"]) + " (" + str(rajju["groom"]["body_part"]) + ")",
            "Same Rajju group: " + ("Yes" if rajju["same_rajju"] else "No"),
            "Traditional classification: " + str(rajju["interpretation"]),
            *("- " + str(item) for item in rajju.get("limitations", [])),
        ])
    if vedha is not None:
        if not isinstance(vedha, dict) or vedha.get("system") != "Vedha Porutham":
            raise ValueError("A valid Vedha Porutham assessment is required.")
        relation = vedha.get("obstructing_relation")
        lines.extend([
            "",
            "VEDHA PORUTHAM",
            "Selected convention: " + str(vedha.get("convention", "Not specified")),
            "Bride Nakshatra: " + str(vedha["bride_nakshatra"]),
            "Groom Nakshatra: " + str(vedha["groom_nakshatra"]),
            "Vedha relation identified: " + ("Yes" if vedha["vedha_present"] else "No"),
            "Obstructing relation: " + (str(relation) if relation else "None in the selected list"),
            "Traditional classification: " + str(vedha["interpretation"]),
            *("- " + str(item) for item in vedha.get("limitations", [])),
        ])
    if mahendra is not None:
        if not isinstance(mahendra, dict) or mahendra.get("system") != "Mahendra Porutham":
            raise ValueError("A valid Mahendra Porutham assessment is required.")
        lines.extend([
            "",
            "MAHENDRA PORUTHAM",
            "Selected convention: " + str(mahendra.get("convention", "Not specified")),
            "Bride Nakshatra: " + str(mahendra["bride_nakshatra"]),
            "Groom Nakshatra: " + str(mahendra["groom_nakshatra"]),
            "Inclusive bride-to-groom count: " + str(mahendra["count_bride_to_groom"]),
            "Favourable count in selected table: " + ("Yes" if mahendra["favourable_count"] else "No"),
            "Traditional classification: " + str(mahendra["interpretation"]),
            *("- " + str(item) for item in mahendra.get("limitations", [])),
        ])
    if stree_deergha is not None:
        if not isinstance(stree_deergha, dict) or stree_deergha.get("system") != "Stree Deergha Porutham":
            raise ValueError("A valid Stree Deergha Porutham assessment is required.")
        lines.extend([
            "",
            "STREE DEERGHA PORUTHAM",
            "Selected convention: " + str(stree_deergha.get("convention", "Not specified")),
            "Bride Nakshatra: " + str(stree_deergha["bride_nakshatra"]),
            "Groom Nakshatra: " + str(stree_deergha["groom_nakshatra"]),
            "Inclusive bride-to-groom count: " + str(stree_deergha["count_bride_to_groom"]),
            "Primary beyond-13 rule met: " + ("Yes" if stree_deergha["primary_rule_met"] else "No"),
            "Reported beyond-7 variant met: " + ("Yes" if stree_deergha["reported_variant_met"] else "No"),
            "Traditional classification: " + str(stree_deergha["interpretation"]),
            *("- " + str(item) for item in stree_deergha.get("limitations", [])),
        ])
    if seventh_navamsa is not None:
        if not isinstance(seventh_navamsa, dict) or seventh_navamsa.get("system") != "Seventh-house and Navamsa comparison":
            raise ValueError("A valid seventh-house and Navamsa comparison is required.")
        lines.extend(["", "SEVENTH-HOUSE AND NAVAMSA COMPARISON",
                      "Selected convention: " + str(seventh_navamsa.get("convention", "Not specified"))])
        for role in ("bride", "groom"):
            person = seventh_navamsa[role]
            lines.append(role.title() + ":")
            for division in ("d1", "d9"):
                item = person[division]
                lines.extend([
                    "  " + division.upper() + " Lagna: " + str(item["ascendant"]),
                    "  " + division.upper() + " seventh-house sign: " + str(item["seventh_house_sign"]),
                    "  " + division.upper() + " seventh-house lord: " + str(item["seventh_house_lord"]) +
                    " in " + str(item["seventh_lord_sign"]) + " (house " + str(item["seventh_lord_house_from_ascendant"]) + ")",
                    "  " + division.upper() + " seventh-house occupants: " + (", ".join(item["seventh_house_occupants"]) or "None"),
                    "  " + division.upper() + " Venus: " + str(item["venus"]["sign"]) + " (house " + str(item["venus"]["house"]) + ")",
                    "  " + division.upper() + " Jupiter: " + str(item["jupiter"]["sign"]) + " (house " + str(item["jupiter"]["house"]) + ")",
                ])
        comp = seventh_navamsa.get("comparison", {})
        lines.extend([
            "Comparative observations (descriptive only):",
            "D1 seventh lords in same sign: " + ("Yes" if comp.get("d1_seventh_lord_same_sign") else "No"),
            "D9 seventh lords in same sign: " + ("Yes" if comp.get("d9_seventh_lord_same_sign") else "No"),
            *("- " + str(item) for item in seventh_navamsa.get("limitations", [])),
        ])
    return "\n".join(lines)
