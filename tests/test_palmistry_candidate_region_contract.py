from PIL import Image
import pytest

from core.palmistry_engine import _crease_candidate_regions


def test_candidate_region_limit_is_bounded_and_validated():
    image = Image.new("L", (180, 180), 0)
    assert _crease_candidate_regions(image, limit=1) == []
    for invalid in (0, 31, True, 1.5):
        with pytest.raises(ValueError):
            _crease_candidate_regions(image, limit=invalid)


def test_candidate_region_output_never_claims_named_line_recognition():
    image = Image.new("L", (180, 180), 0)
    regions = _crease_candidate_regions(image)
    assert all(region["review_status"] == "candidate_only" for region in regions)
