"""Explainable Ashtakoota aggregation; absent components remain unassessed."""
MAX_POINTS = {"varna": 1, "vashya": 2, "tara": 3, "yoni": 4,
              "maitri": 5, "gana": 6, "bhakoot": 7, "nadi": 8}

def explain_ashtakoota(scores):
    if not isinstance(scores, dict):
        raise ValueError("scores must be a mapping")
    unknown = set(scores) - set(MAX_POINTS)
    if unknown:
        raise ValueError(f"unknown koota: {sorted(unknown)}")
    rows, earned, possible = [], 0.0, 0.0
    for key, maximum in MAX_POINTS.items():
        value = scores.get(key)
        if value is None:
            rows.append({"koota": key, "status": "not_assessed", "earned": None, "maximum": maximum})
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= maximum:
            raise ValueError(f"{key} score must be between 0 and {maximum}")
        earned += value; possible += maximum
        rows.append({"koota": key, "status": "assessed", "earned": value, "maximum": maximum})
    return {"components": rows, "earned_points": earned, "assessed_maximum": possible,
            "full_score_maximum": 36, "coverage": len(scores) / 8,
            "complete": len(scores) == 8}
