"""Guard the reproducible Android debug-APK release contract."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github" / "workflows" / "android.yml").read_text(encoding="utf-8")
SPEC = (ROOT / "buildozer.spec").read_text(encoding="utf-8")


def test_android_toolchain_versions_are_explicitly_pinned():
    assert 'python-version: "3.11"' in WORKFLOW
    assert 'java-version: "17"' in WORKFLOW
    assert '"cython==0.29.34"' in WORKFLOW
    assert '"buildozer==1.6.0"' in WORKFLOW
    assert "ndk;28.2.13676358" in WORKFLOW
    assert "build-tools;36.0.0" in WORKFLOW


def test_buildozer_android_targets_match_ci_sdk_and_ndk():
    assert re.search(r"^android\.api\s*=\s*36$", SPEC, re.MULTILINE)
    assert re.search(r"^android\.minapi\s*=\s*31$", SPEC, re.MULTILINE)
    assert re.search(r"^android\.ndk\s*=\s*28c$", SPEC, re.MULTILINE)
    assert "ndk/28.2.13676358" in SPEC
    assert "arm64-v8a, armeabi-v7a" in SPEC
    assert "p4a.commit = 72c948f1de8d87cb4640d534c480b07e99f89c5b" in SPEC


def test_release_pipeline_verifies_apk_before_upload():
    required_steps = (
        "Run complete test suite",
        "Build debug APK",
        "Verify APK signature and checksum",
        "Audit APK permissions and manifest protections",
        "Scan APK with ClamAV",
        "name: JyotiSangam-debug-apk",
    )
    positions = [WORKFLOW.index(step) for step in required_steps]
    assert positions == sorted(positions)
    assert "apksigner" in WORKFLOW
    assert "verify --verbose" in WORKFLOW
    assert "sha256sum" in WORKFLOW
    assert "retention-days: 14" in WORKFLOW


def test_apk_build_uses_dedicated_kundali_and_report_workflow_tests():
    for test_file in (
        "test_dashboard_navigation.py",
        "test_report_mode_selector.py",
        "test_android_startup_compat.py",
        "test_forecast_payload_validation.py",
    ):
        assert (ROOT / "tests" / test_file).is_file()
    assert 'text="GENERATE KUNDALI"' in (ROOT / "main.py").read_text(encoding="utf-8")

def test_release_artifact_includes_apk_verification_receipts():
    artifact = WORKFLOW.split("name: JyotiSangam-debug-apk", 1)[1]
    for receipt in (
        "bin/*.apk",
        "bin/SHA256SUMS.txt",
        "bin/APK_PERMISSIONS.txt",
        "bin/APK_MANIFEST_AUDIT.txt",
    ):
        assert receipt in artifact


def test_signed_release_binds_apk_to_configured_keystore_certificate():
    release = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert "keytool -exportcert" in release
    assert "Signer #1 certificate SHA-256 digest" in release
    assert "APK signer certificate does not match" in release
    assert "sha256sum --check bin/SHA256SUMS.txt" in release
    assert "RELEASE_VERIFICATION.json" in release
    assert "APK_SIGNER_CERTIFICATE.txt" in release
