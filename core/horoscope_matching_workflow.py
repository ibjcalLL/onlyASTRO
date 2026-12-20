"""Presentation helpers for the Horoscope Matching dashboard."""


def format_ashtakoota_summary(result, manglik=None, rajju=None, vedha=None, mahendra=None, stree_deergha=None):
    """Format validated Ashtakoota output for the on-device matching view."""
    if not isinstance(result, dict) or result.get("system") != "Ashtakoota / Guna Milan":
        raise ValueError("A valid Ashtakoota result is required.")
    kootas = result.get("kootas")
    if not isinstance(kootas, list) or len(kootas) != 8:
        raise ValueError("The matching result must contain all eight Koota factors.")
    maximum = sum(float(item.get("maximum", 0)) for item in kootas if isinstance(item, dict))
    total = float(result.get("total_points", -1))
    if maximum != 36 or not 0 <= total <= 36:
        raise ValueError("The Ashtakoota score is outside the valid 0–36 range.")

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
        if not isinstance(item, dict) or not item.get("name"):
            raise ValueError("A Koota entry is incomplete.")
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
            "Vedha relation identified: " + ("Yes" if not vedha["vedha_present"] else "No"),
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
    if stree_deergha is not None:\n        if not isinstance(stree_deergha, dict) or stree_deergha.get("system") != "Stree Deergha Porutham":\n            raise ValueError("A valid Stree Deergha Porutham assessment is required.")\n        lines.extend([\n            "",\n            "STREE DEERGHA PORUTHAM",\n            "Selected convention: " + str(stree_deergha.get("convention", "Not specified")),\n            "Bride Nakshatra: " + str(stree_deergha["bride_nakshatra"]),\n            "Groom Nakshatra: " + str(stree_deergha["groom_nakshatra"]),\n            "Inclusive bride-to-groom count: " + str(stree_deergha["count_bride_to_groom"]),\n            "Primary beyond-13 rule met: " + ("Yes" if stree_deergha["primary_rule_met"] else "No"),\n            "Reported beyond-7 variant met: " + ("Yes" if stree_deergha["reported_variant_met"] else "No"),\n            "Traditional classification: " + str(stree_deergha["interpretation"]),\n            *("- " + str(item) for item in stree_deergha.get("limitations", [])),\n        ])\n    return "\n".join(lines)
