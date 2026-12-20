"""Palmistry observation and photo-quality analysis.

Image processing is deliberately conservative: it checks framing, exposure,
sharpness and crease-like contrast. It does NOT claim to identify named
palm lines, predict events, identify a person, or classify fingerprints from
a palm photograph. Fingerprint patterns require a separate fingertip close-up
and explicit manual confirmation.
"""
from __future__ import annotations

from math import isfinite


LINE_QUALITIES = ("clear", "moderate", "faint", "fragmented", "unclear", "not_observed")
MOUNT_LEVELS = ("low", "balanced", "prominent", "very_prominent", "not_assessed")
FINGERPRINT_TYPES = ("arch", "tented_arch", "ulnar_loop", "radial_loop", "whorl",
                     "plain_whorl", "central_pocket_whorl", "double_loop_whorl",
                     "accidental_whorl", "not_assessed")


def _number(value, name, minimum=0.0, maximum=10.0):
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValueError(name + " must be numeric.")
    if not isfinite(result) or not minimum <= result <= maximum:
        raise ValueError(name + " must be between " + str(minimum) + " and " + str(maximum) + ".")
    return result


def analyze_hand_observations(observations):
    """Validate extended line, mount, proportion and fingertip observations."""
    data = dict(observations or {})
    result = {"line_quality": {}, "mount_gradation": {}, "morphology": {}, "fingerprints": {}}
    for line in ("life_line", "head_line", "heart_line", "fate_line", "sun_line", "mercury_line"):
        value = data.get(line + "_quality", "not_observed")
        if value not in LINE_QUALITIES:
            raise ValueError("Invalid quality for " + line)
        result["line_quality"][line] = value
    for mount in ("Jupiter", "Saturn", "Apollo", "Mercury", "Venus", "Luna", "Upper Mars", "Lower Mars"):
        value = data.get("mount_" + mount.lower().replace(" ", "_"), "not_assessed")
        if value not in MOUNT_LEVELS:
            raise ValueError("Invalid gradation for " + mount)
        result["mount_gradation"][mount] = value
    for key in ("palm_length_width_ratio", "middle_finger_palm_ratio", "index_ring_ratio",
                "thumb_length_palm_ratio", "finger_spread_degrees"):
        if data.get(key) not in (None, ""):
            maximum = 180.0 if key == "finger_spread_degrees" else 3.0
            result["morphology"][key] = _number(data[key], key, 0.0, maximum)
    for finger in ("thumb", "index", "middle", "ring", "little"):
        value = data.get("fingerprint_" + finger, "not_assessed")
        if value not in FINGERPRINT_TYPES:
            raise ValueError("Invalid fingerprint pattern for " + finger)
        result["fingerprints"][finger] = value
    return result


def analyze_palm_photo(path, max_bytes=20 * 1024 * 1024):
    """Return conservative image-quality and crease-contrast diagnostics.

    Pillow is supplied transitively by Kivy. Missing Pillow or unreadable
    files produce a clear ValueError rather than fabricated recognition.
    """
    import os
    if not path or not os.path.isfile(path):
        raise ValueError("Palm photo file is unavailable.")
    if os.path.getsize(path) <= 0 or os.path.getsize(path) > max_bytes:
        raise ValueError("Palm photo must be between 1 byte and 20 MB.")
    try:
        from PIL import Image, ImageStat, ImageFilter, ImageChops
        with Image.open(path) as source:
            source.verify()
        with Image.open(path) as source:
            image = source.convert("L")
            width, height = image.size
            if width < 160 or height < 160:
                raise ValueError("Photo is too small; use at least 160 × 160 pixels.")
            # Central region avoids making claims about the background.
            crop = image.crop((int(width*.12), int(height*.12), int(width*.88), int(height*.88)))
            crop.thumbnail((320, 320))
            stats = ImageStat.Stat(crop)
            mean_luminance = float(stats.mean[0])
            contrast = float(stats.stddev[0])
            edges = crop.filter(ImageFilter.FIND_EDGES)
            edge_strength = float(ImageStat.Stat(edges).mean[0])
            # High-pass response is a quality/texture cue, not line semantics.
            blurred = crop.filter(ImageFilter.GaussianBlur(radius=2))
            difference = ImageChops.difference(crop, blurred)
            detail = float(ImageStat.Stat(difference).mean[0])
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Cannot analyse this image: " + str(exc)[:120])
    exposure = "balanced" if 45 <= mean_luminance <= 210 else ("too_dark" if mean_luminance < 45 else "too_bright")
    sharpness = "usable" if detail >= 7 and edge_strength >= 8 else "soft_or_low_detail"
    contrast_band = "high" if contrast >= 58 else ("moderate" if contrast >= 28 else "low")
    return {
        "image_size": [width, height],
        "exposure": exposure,
        "sharpness": sharpness,
        "contrast": contrast_band,
        "mean_luminance": round(mean_luminance, 1),
        "contrast_stddev": round(contrast, 1),
        "edge_strength": round(edge_strength, 1),
        "detail_score": round(detail, 1),
        "crease_like_detail": "visible" if detail >= 7 and edge_strength >= 8 else "insufficient_for_reliable_visual_review",
        "recognition_scope": "photo quality and crease-like texture only; named palm-line recognition is not claimed",
    }


def build_palmistry_analysis(left=None, right=None, left_photo=None, right_photo=None):
    """Create bilateral analysis while preserving unknowns and provenance."""
    result = {}
    for hand, observations, photo in (("left", left, left_photo), ("right", right, right_photo)):
        result[hand] = {"observations": analyze_hand_observations(observations or {})}
        if photo:
            result[hand]["photo_quality"] = analyze_palm_photo(photo)
    return result

def school_specific_lenses(observations):
    """Return bounded, non-predictive perspectives from named interpretive schools."""
    data = analyze_hand_observations(observations or {})
    return {
        "Indian Hasta Samudrika": {
            "focus": "traditional hand form, mounts and major-line descriptors",
            "observations": data["line_quality"],
            "limit": "regional texts and line/mount correspondences vary; no single canonical rule table is asserted",
        },
        "Western Cheiromancy (Cheiro-influenced)": {
            "focus": "major-line continuity, hand form and finger proportions",
            "observations": {**data["line_quality"], **data["morphology"]},
            "limit": "historical authors differ; interpretive symbolism is not validated prediction",
        },
        "Chinese Shou Xiang": {
            "focus": "hand morphology and traditional palm features",
            "observations": data["mount_gradation"],
            "limit": "schools and regional conventions differ; these labels are comparative prompts only",
        },
        "Benham-style descriptive analysis": {
            "focus": "line form, hand structure and observed detail",
            "observations": data["line_quality"],
            "limit": "not a clinical or scientifically validated assessment",
        },
        "Modern descriptive morphology": {
            "focus": "measured proportions and visible morphology",
            "observations": data["morphology"],
            "limit": "descriptive measurements only; no personality, health or fate inference",
        },
    }
