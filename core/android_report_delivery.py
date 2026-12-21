"""Android Downloads and share-sheet delivery for generated reports.

Uses Android's MediaStore Downloads collection (scoped storage) and the
standard ACTION_SEND text share sheet. No broad storage permission is needed.
"""
import os


def save_to_downloads(source_path, display_name, mime_type):
    """Copy a generated artifact into Download/JyotiSangam using MediaStore.

    Returns the relative Downloads path. Raises RuntimeError when Android's
    MediaStore is unavailable or publication fails; callers may then retain
    the app-private staged file and report the failure clearly.
    """
    if not isinstance(source_path, (str, os.PathLike)) or not os.path.isfile(source_path):
        raise ValueError("A generated report file is required.")
    if not isinstance(display_name, str) or not display_name.strip():
        raise ValueError("A download filename is required.")
    if not isinstance(mime_type, str) or "/" not in mime_type:
        raise ValueError("A valid report MIME type is required.")
    try:
        from jnius import autoclass
        activity_class = autoclass("org.kivy.android.PythonActivity")
        media_store_downloads = autoclass("android.provider.MediaStore$Downloads")
        content_values = autoclass("android.content.ContentValues")
        java_integer = autoclass("java.lang.Integer")
    except ImportError as exc:
        raise RuntimeError("Android Downloads is available only on an Android device.") from exc

    activity = activity_class.mActivity
    resolver = activity.getContentResolver()
    values = content_values()
    values.put("display_name", display_name)
    values.put("mime_type", mime_type)
    values.put("relative_path", "Download/JyotiSangam")
    values.put("is_pending", java_integer.valueOf(1))
    uri = None
    try:
        uri = resolver.insert(media_store_downloads.getContentUri("external"), values)
        if uri is None:
            raise RuntimeError("Android could not create the Downloads entry.")
        output = resolver.openOutputStream(uri, "w")
        if output is None:
            raise RuntimeError("Android could not open the Downloads entry.")
        try:
            with open(source_path, "rb") as source:
                while True:
                    chunk = source.read(65536)
                    if not chunk:
                        break
                    for value in chunk:
                        output.write(value)
            output.flush()
        finally:
            output.close()
        ready = content_values()
        ready.put("is_pending", java_integer.valueOf(0))
        resolver.update(uri, ready, None, None)
        return "Download/JyotiSangam/" + display_name
    except Exception:
        if uri is not None:
            try:
                resolver.delete(uri, None, None)
            except Exception:
                pass
        raise


def share_report_text(report_text, chooser_title="Share JyotiSangam report"):
    """Open Android's standard share sheet with the complete readable report."""
    if not isinstance(report_text, str) or not report_text.strip():
        raise ValueError("Generate a non-empty report before sharing.")
    try:
        from jnius import autoclass
        activity_class = autoclass("org.kivy.android.PythonActivity")
        intent_class = autoclass("android.content.Intent")
    except ImportError as exc:
        raise RuntimeError("The Android share sheet is available only on Android.") from exc

    intent = intent_class(intent_class.ACTION_SEND)
    intent.setType("text/plain")
    intent.putExtra(intent_class.EXTRA_TEXT, report_text)
    chooser = intent_class.createChooser(intent, chooser_title)
    activity_class.mActivity.startActivity(chooser)
    return True
