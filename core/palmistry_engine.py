"""Palmistry observation and conservative photo-quality analysis.

Image processing reports image quality and candidate crease-like regions only.
It does not assign named palm lines, predict events, identify people, or infer
fingerprint classes from a palm photograph. Fingerprint categories require a
separate fingertip image and explicit manual confirmation.
"""
from __future__ import annotations

from math import isfinite


LINE_QUALITIES = ("clear", "moderate", "faint", "fragmented", "unclear", "not_observed")
MOUNT_LEVELS = ("low", "balanced", "prominent", "very_prominent", "not_assessed")
FINGERPRINT_TYPES = ("arch", "tented_arch", "ulnar_loop", "radial_loop", "whorl",
                     "plain_whorl", "central_pocket_whorl", "double_loop_whorl",
                     "accidental_whorl", "not_assessed")


def _number(value, name, minimum=0.0, maximum=10.0):
    if isinstance(value, bool):
        raise ValueError(name + " must be numeric, not boolean.")
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValueError(name + " must be numeric.")
    if not isfinite(result) or not minimum <= result <= maximum:
        raise ValueError(name + " must be between " + str(minimum) + " and " + str(maximum) + ".")
    return result


def analyze_hand_observations(observations):
    """Validate extended line, mount, proportion and fingertip observations."""
    if observations is not None and not isinstance(observations, dict):
        raise TypeError("Palmistry observations must be a mapping.")
    data = dict(observations or {})
    recognized = {
        "life_line_quality", "head_line_quality", "heart_line_quality", "fate_line_quality",
        "sun_line_quality", "mercury_line_quality",
        "mount_jupiter", "mount_saturn", "mount_apollo", "mount_mercury",
        "mount_venus", "mount_luna", "mount_upper_mars", "mount_lower_mars",
        "palm_length_width_ratio", "middle_finger_palm_ratio", "index_ring_ratio",
        "thumb_length_palm_ratio", "finger_spread_degrees",
        *( "fingerprint_" + finger for finger in ("thumb", "index", "middle", "ring", "little") ),
        "hand_shape", "life_line", "head_line", "heart_line", "fate_line", "thumb",
        "fingers", "mounts",
    }
    result = {"line_quality": {}, "mount_gradation": {}, "morphology": {}, "fingerprints": {},
              "unrecognized_fields": sorted(str(key) for key in data if key not in recognized)}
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


def _crease_candidate_regions(image, limit=12):
    """Find elongated edge-connected regions as review prompts, not named lines."""
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 30:
        raise ValueError("Candidate region limit must be an integer from 1 to 30.")
    from collections import deque
    from PIL import ImageFilter

    sample = image.copy()
    sample.thumbnail((180, 180))
    edges = sample.filter(ImageFilter.FIND_EDGES)
    pixels = edges.load()
    width, height = edges.size
    # A fixed threshold makes this diagnostic deterministic across runs.
    active = {(x, y) for y in range(height) for x in range(width)
              if pixels[x, y] >= 42}
    regions = []
    while active:
        seed = active.pop()
        queue = deque([seed])
        points = [seed]
        min_x = max_x = seed[0]
        min_y = max_y = seed[1]
        while queue:
            x, y = queue.popleft()
            for ny in range(max(0, y - 1), min(height, y + 2)):
                for nx in range(max(0, x - 1), min(width, x + 2)):
                    point = (nx, ny)
                    if point in active:
                        active.remove(point)
                        queue.append(point)
                        points.append(point)
                        min_x, max_x = min(min_x, nx), max(max_x, nx)
                        min_y, max_y = min(min_y, ny), max(max_y, ny)
        box_w, box_h = max_x - min_x + 1, max_y - min_y + 1
        long_side, short_side = max(box_w, box_h), max(1, min(box_w, box_h))
        elongation = long_side / short_side
        if len(points) >= 9 and long_side >= 12 and elongation >= 1.8:
            regions.append({
                "bbox_normalized": [
                    round(min_x / width, 3), round(min_y / height, 3),
                    round((max_x + 1) / width, 3), round((max_y + 1) / height, 3)
                ],
                "orientation": "mostly_horizontal" if box_w >= box_h else "mostly_vertical",
                "elongation": round(elongation, 2),
                "edge_pixels": len(points),
                "review_status": "candidate_only",
            })
    # Coordinates provide stable tie-breakers when candidate metrics match.
    regions.sort(key=lambda item: (-item["elongation"], -item["edge_pixels"], item["bbox_normalized"]))
    return regions[:max(1, min(int(limit), 30))]


def analyze_palm_photo(path, max_bytes=20 * 1024 * 1024, max_pixels=25_000_000):
    """Return conservative image-quality and candidate-region diagnostics.

    The input is read for this analysis only; this function does not upload or
    persist the photograph. Named palm-line recognition remains unimplemented.
    """
    import os
    if not isinstance(path, (str, os.PathLike)) or not os.fspath(path).strip():
        raise ValueError("Palm photo file is unavailable.")
    if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes < 1:
        raise ValueError("max_bytes must be a positive integer.")
    if isinstance(max_pixels, bool) or not isinstance(max_pixels, int) or max_pixels < 1:
        raise ValueError("max_pixels must be a positive integer.")
    if not os.path.isfile(path):
        raise ValueError("Palm photo file is unavailable.")
    if os.path.getsize(path) <= 0 or os.path.getsize(path) > max_bytes:
        raise ValueError("Palm photo exceeds the configured byte limit.")
    try:
        from PIL import Image, ImageStat, ImageFilter, ImageChops, ImageOps
        with Image.open(path) as source:
            source.verify()
        with Image.open(path) as source:
            oriented = ImageOps.exif_transpose(source)
            width, height = oriented.size
            if width * height > max_pixels:
                raise ValueError("Palm photo exceeds the configured pixel limit.")
            image = oriented.convert("L")
            if width < 160 or height < 160:
                raise ValueError("Photo is too small; use at least 160 × 160 pixels.")
            crop = image.crop((int(width*.12), int(height*.12), int(width*.88), int(height*.88)))
            crop.thumbnail((320, 320))
            stats = ImageStat.Stat(crop)
            mean_luminance = float(stats.mean[0])
            contrast = float(stats.stddev[0])
            edges = crop.filter(ImageFilter.FIND_EDGES)
            edge_strength = float(ImageStat.Stat(edges).mean[0])
            blurred = crop.filter(ImageFilter.GaussianBlur(radius=2))
            difference = ImageChops.difference(crop, blurred)
            detail = float(ImageStat.Stat(difference).mean[0])
            candidates = _crease_candidate_regions(crop)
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
        "crease_candidate_regions": candidates,
        "candidate_count": len(candidates),
        "candidate_method": "thresholded edge-connected elongated regions; visual review required",
        "recognition_scope": "candidate crease-like regions only; no named palm-line recognition or fate inference",
        "human_review_required": True,
        "model_inference_performed": False,
        "photo_storage": "not_performed_by_analysis_function",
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
