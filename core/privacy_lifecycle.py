"""Safe lifecycle controls for app-private exported report files."""
from pathlib import Path


REPORT_DIRECTORY = "reports"
REPORT_PREFIX = "JyotiSangam_"
REPORT_SUFFIX = ".pdf"


def _report_directory(user_data_dir):
    root = Path(user_data_dir).expanduser().resolve()
    candidate = root / REPORT_DIRECTORY
    # Do not follow a reports-directory symlink outside the app-private root.
    if candidate.is_symlink():
        raise ValueError("The private reports directory must not be a symbolic link.")
    resolved = candidate.resolve()
    if resolved.parent != root:
        raise ValueError("The reports directory is outside app-private storage.")
    return resolved


def list_exported_reports(user_data_dir):
    """List only regular JyotiSangam PDF exports in the app-private reports folder."""
    directory = _report_directory(user_data_dir)
    if not directory.is_dir():
        return ()
    return tuple(sorted(
        path for path in directory.iterdir()
        if path.is_file() and not path.is_symlink()
        and path.name.startswith(REPORT_PREFIX)
        and path.suffix.lower() == REPORT_SUFFIX
    ))


def delete_exported_reports(user_data_dir):
    """Delete only app-generated PDF exports; preserve unrelated files and folders."""
    paths = list_exported_reports(user_data_dir)
    deleted = 0
    for path in paths:
        # Re-check the resolved parent immediately before unlinking.
        if path.is_symlink() or path.resolve().parent != _report_directory(user_data_dir):
            continue
        path.unlink()
        deleted += 1
    return deleted


def delete_palm_photo_files(user_data_dir, hand=None):
    """Delete app-copied palm originals/previews for one or both hands only."""
    if hand not in (None, "left", "right"):
        raise ValueError("Hand must be left, right or None.")
    root = Path(user_data_dir).expanduser().resolve()
    directory = root / "palm_photos"
    if directory.is_symlink():
        raise ValueError("The private palm-photo directory must not be a symbolic link.")
    if not directory.exists():
        return 0
    resolved = directory.resolve()
    if resolved.parent != root or not resolved.is_dir():
        raise ValueError("Palm-photo directory is outside app-private storage.")
    prefixes = ("left_palm", "right_palm") if hand is None else (hand + "_palm",)
    deleted = 0
    for path in resolved.iterdir():
        if path.is_symlink() or not path.is_file():
            continue
        if path.name.startswith(prefixes):
            if path.resolve().parent == resolved:
                path.unlink()
                deleted += 1
    return deleted
