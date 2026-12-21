"""Safe lifecycle controls for app-private exported report files."""
from pathlib import Path
import os
import secrets
import stat

REPORT_DIRECTORY = "reports"
REPORT_PREFIX = "JyotiSangam_"
REPORT_SUFFIX = ".pdf"


def best_effort_secure_delete(path):
    """Overwrite then unlink a private regular file; not a flash-media guarantee.

    Android flash storage uses wear-levelling and filesystem encryption, so
    software overwrite cannot guarantee physical erasure. Android report
    history uses Keystore key deletion for cryptographic erasure instead.
    """
    target = Path(path)
    try:
        info = target.lstat()
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise ValueError("Secure deletion accepts regular non-symlink files only.")
    size = info.st_size
    if size:
        with target.open("r+b", buffering=0) as stream:
            remaining = size
            while remaining:
                chunk = min(1024 * 1024, remaining)
                stream.write(secrets.token_bytes(chunk))
                remaining -= chunk
            stream.flush()
            os.fsync(stream.fileno())
    target.unlink()
    return True


def _report_directory(user_data_dir):
    root = Path(user_data_dir).expanduser().resolve()
    candidate = root / REPORT_DIRECTORY
    if candidate.is_symlink():
        raise ValueError("The private reports directory must not be a symbolic link.")
    resolved = candidate.resolve()
    if resolved.parent != root:
        raise ValueError("The reports directory is outside app-private storage.")
    return resolved


def list_exported_reports(user_data_dir):
    directory = _report_directory(user_data_dir)
    if not directory.is_dir():
        return ()
    return tuple(sorted(path for path in directory.iterdir()
        if path.is_file() and not path.is_symlink()
        and path.name.startswith(REPORT_PREFIX) and path.suffix.lower() == REPORT_SUFFIX))


def delete_exported_reports(user_data_dir):
    paths = list_exported_reports(user_data_dir)
    deleted = 0
    for path in paths:
        if path.is_symlink() or path.resolve().parent != _report_directory(user_data_dir):
            continue
        deleted += int(best_effort_secure_delete(path))
    return deleted


def delete_palm_photo_files(user_data_dir, hand=None):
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
        if path.name.startswith(prefixes) and path.resolve().parent == resolved:
            deleted += int(best_effort_secure_delete(path))
    return deleted
