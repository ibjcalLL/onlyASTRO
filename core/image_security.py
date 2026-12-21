"""Strict validation and safe normalization for user-selected palm images."""
from pathlib import Path
import stat
import warnings

from PIL import Image


MAX_IMAGE_BYTES = 20 * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000
ALLOWED_IMAGE_FORMATS = frozenset({"JPEG", "PNG", "WEBP"})


def create_safe_image_preview(source_path, preview_path):
    """Validate an untrusted image and write a metadata-stripped JPEG preview.

    Only regular, non-symlink files with an allow-listed decoded image format
    are accepted. Both compressed size and decoded pixel count are bounded.
    """
    source = Path(source_path)
    preview = Path(preview_path)
    try:
        info = source.lstat()
    except OSError as exc:
        raise ValueError("The selected image is unavailable.") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise ValueError("The selected image must be a regular file.")
    if info.st_size <= 0 or info.st_size > MAX_IMAGE_BYTES:
        raise ValueError("Each palm image must be between 1 byte and 20 MB.")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(source) as image:
                if image.format not in ALLOWED_IMAGE_FORMATS:
                    raise ValueError("Use a JPEG, PNG or WebP image.")
                if getattr(image, "n_frames", 1) != 1:
                    raise ValueError("Animated images are not supported.")
                width, height = image.size
                if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:
                    raise ValueError("The image dimensions are too large.")
                image.verify()

            with Image.open(source) as image:
                if image.format not in ALLOWED_IMAGE_FORMATS:
                    raise ValueError("Use a JPEG, PNG or WebP image.")
                image.load()
                width, height = image.size
                if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:
                    raise ValueError("The image dimensions are too large.")
                image.convert("RGB").save(
                    preview, format="JPEG", quality=90, optimize=True
                )
    except ValueError:
        try:
            preview.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    except (OSError, SyntaxError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as exc:
        try:
            preview.unlink(missing_ok=True)
        except OSError:
            pass
        raise ValueError("The selected file is not a safe, valid image.") from exc

    return str(preview)
