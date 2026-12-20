"""Explicit regional convention selection; never silently mix rule sets."""
PROFILES = {
    "north_indian": {"label": "North Indian", "score_system": "ashtakoota_36", "porutham": False},
    "south_indian": {"label": "South Indian", "score_system": "porutham", "porutham": True},
    "kerala": {"label": "Kerala", "score_system": "regional_porutham", "porutham": True},
}

def get_convention_profile(key):
    if key not in PROFILES:
        raise ValueError(f"unsupported convention profile: {key}")
    profile = dict(PROFILES[key])
    profile["key"] = key
    profile["requires_user_selection"] = True
    return profile

def ensure_same_convention(bride_profile, groom_profile):
    a, b = bride_profile.get("convention"), groom_profile.get("convention")
    if not a or not b:
        return {"compatible": False, "status": "convention_not_selected"}
    return {"compatible": a == b, "status": "compatible" if a == b else "mixed_conventions_rejected"}
