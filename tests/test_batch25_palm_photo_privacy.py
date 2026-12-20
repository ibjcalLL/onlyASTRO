from core.privacy_lifecycle import delete_palm_photo_files


def test_palm_photo_deletion_is_hand_specific_and_preserves_unrelated_files(tmp_path):
    folder = tmp_path / "palm_photos"
    folder.mkdir()
    left = folder / "left_palm_original.jpg"
    right = folder / "right_palm_original.jpg"
    unrelated = folder / "notes.txt"
    for path in (left, right, unrelated): path.write_bytes(b"data")
    assert delete_palm_photo_files(tmp_path, hand="left") == 1
    assert not left.exists() and right.exists() and unrelated.exists()


def test_palm_photo_deletion_rejects_unknown_hand(tmp_path):
    import pytest
    with pytest.raises(ValueError): delete_palm_photo_files(tmp_path, hand="both")
