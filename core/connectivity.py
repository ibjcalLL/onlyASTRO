"""Fail-closed internet availability checks for JyotiSangam.

Android requires an active network reported by Android as both internet-capable
and system-validated. Desktop development uses a bounded HTTPS 204 probe.
"""
import http.client
import ssl
import sys

# Android NetworkCapabilities constants from android.net.NetworkCapabilities.
NET_CAPABILITY_INTERNET = 12
NET_CAPABILITY_VALIDATED = 16


def _android_internet_validated():
    """Return True only for Android's active, system-validated network."""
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


def _desktop_internet_reachable():
    """Verify public internet reachability with a short, uncached HTTPS probe."""
    connection = http.client.HTTPSConnection(
        "connectivitycheck.gstatic.com",
        timeout=3,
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


def internet_is_available():
    """Fail closed: inability to verify internet keeps the application locked."""
    try:
        if sys.platform == "android":
            return _android_internet_validated() is True
        return _desktop_internet_reachable() is True
    except Exception:
        return False
