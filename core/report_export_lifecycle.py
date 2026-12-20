"""Safe staging and publication helpers for report export files."""
import os
import tempfile
from contextlib import contextmanager


@contextmanager
def staged_output_path(destination, suffix=None):
    """Yield a same-directory temporary path and atomically publish on success.

    The caller writes the artifact to the yielded path. If the caller raises,
    the destination is left untouched and the temporary file is removed.
    """
    if not isinstance(destination, (str, os.PathLike)) or not str(destination).strip():
        raise ValueError("A non-empty destination path is required.")
    target = os.path.abspath(os.fspath(destination))
    parent = os.path.dirname(target)
    os.makedirs(parent, exist_ok=True)
    extension = suffix if isinstance(suffix, str) and suffix else os.path.splitext(target)[1]
    descriptor, temporary = tempfile.mkstemp(
        prefix=".jyotisangam-export-", suffix=extension, dir=parent
    )
    os.close(descriptor)
    try:
        yield temporary
        if not os.path.isfile(temporary) or os.path.getsize(temporary) == 0:
            raise ValueError("Staged export is missing or empty.")
        os.replace(temporary, target)
        temporary = None
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)


def remove_export(path):
    """Remove one export file, returning False when it is already absent."""
    if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
        raise ValueError("A non-empty export path is required.")
    target = os.path.abspath(os.fspath(path))
    try:
        os.remove(target)
        return True
    except FileNotFoundError:
        return False
