"""Fail-closed internet availability checks for JyotiSangam.

Android first checks the active network's system validation state. If Android's
Java connectivity API is unavailable or reports an inconclusive result, a
bounded HTTPS 204 probe verifies real internet reachability. Desktop uses the
same bounded probe.
"""
import http.client
import os
import ssl
import sys

# Android NetworkCapabilities constants from android.net.NetworkCapabilities.
NET_CAPABILITY_INTERNET = 12
NET_CAPABILITY_VALIDATED = 16


def _is_android_runtime():
    """Detect Android using Python-for-Android/Kivy signals, not sys.platform alone.

    CPython builds for Android can report sys.platform == 'linux'. Kivy and
    python-for-android expose Android-specific environment/platform markers.
    """
    if sys.platform == "android":
        return True
    if os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_PRIVATE"):
        return True
    try:
        from kivy.utils import platform as kivy_platform
        return kivy_platform == "android"
    except Exception:
        return False


def _android_internet_validated():
    """Return True only when Android reports an active validated network."""
    from jnius import autoclass

    activity = autoclass("org.kivy.android.PythonActivity").mActivity
    if activity is None:
        return False
    manager = activity.getSystemService("connectivity")
    if manager is None:
        return False
    network = manager.getActiveNetwork()
    if network is None:
        return False
    capabilities = manager.getNetworkCapabilities(network)
    if capabilities is None:
        return False
    return bool(
        capabilities.hasCapability(NET_CAPABILITY_INTERNET)
        and capabilities.hasCapability(NET_CAPABILITY_VALIDATED)
    )


def _https_internet_reachable():
    """Verify public internet reachability with a short, uncached HTTPS probe."""
    connection = http.client.HTTPSConnection(
        "connectivitycheck.gstatic.com",
        timeout=5,
        context=ssl.create_default_context(),
    )
    try:
        connection.request(
            "GET", "/generate_204", headers={"Cache-Control": "no-cache"}
        )
        response = connection.getresponse()
        response.read(1)
        return response.status == 204
    finally:
        connection.close()


# Keep the previous helper name for callers/tests that may rely on it.
def _desktop_internet_reachable():
    return _https_internet_reachable()


def internet_is_available():
    """Fail closed unless Android validation or a real HTTPS probe succeeds."""
    if _is_android_runtime():
        try:
            if _android_internet_validated():
                return True
        except Exception:
            # Java bridge/API failures must not falsely label an online phone
            # as offline; verify actual internet reachability below.
            pass
    try:
        return _https_internet_reachable() is True
    except Exception:
        return False
