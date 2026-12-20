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
