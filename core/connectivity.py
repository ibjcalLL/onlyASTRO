"""Android-aware, fail-closed internet checks with user-visible diagnostics."""
import http.client
import os
import socket
import ssl
import sys

NET_CAPABILITY_INTERNET = 12
NET_CAPABILITY_VALIDATED = 16


def _is_android_runtime():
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


def _https_probe():
    """Return status and a concise diagnostic for the bounded HTTPS probe."""
    connection = None
    try:
        connection = http.client.HTTPSConnection(
            "connectivitycheck.gstatic.com",
            timeout=5,
            context=ssl.create_default_context(),
        )
        connection.request("GET", "/generate_204", headers={"Cache-Control": "no-cache"})
        response = connection.getresponse()
        response.read(1)
        return {"reachable": response.status == 204, "status": response.status, "error": ""}
    except socket.gaierror as exc:
        return {"reachable": False, "status": None, "error": "DNS: " + str(exc)}
    except ssl.SSLError as exc:
        return {"reachable": False, "status": None, "error": "SSL: " + str(exc)}
    except (TimeoutError, socket.timeout) as exc:
        return {"reachable": False, "status": None, "error": "Timeout: " + str(exc)}
    except Exception as exc:
        return {"reachable": False, "status": None, "error": type(exc).__name__ + ": " + str(exc)}
    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass


def _https_internet_reachable():
    return _https_probe()["reachable"]


def _desktop_internet_reachable():
    return _https_internet_reachable()


def internet_diagnostics():
    """Run the same checks as the gate and retain reasons when a check fails."""
    android = _is_android_runtime()
    result = {
        "connected": False,
        "android_detected": android,
        "android_validation": "not checked",
        "android_error": "",
        "https_reachable": False,
        "https_status": None,
        "https_error": "",
    }
    if android:
        try:
            validated = _android_internet_validated()
            result["android_validation"] = "validated" if validated else "not validated"
            if validated:
                result["connected"] = True
                return result
        except Exception as exc:
            result["android_validation"] = "check failed"
            result["android_error"] = type(exc).__name__ + ": " + str(exc)
    probe = _https_probe()
    result["https_reachable"] = probe["reachable"]
    result["https_status"] = probe["status"]
    result["https_error"] = probe["error"]
    result["connected"] = probe["reachable"] is True
    return result


def internet_is_available():
    """Compatibility wrapper; online-only policy remains fail-closed."""
    return internet_diagnostics()["connected"]
