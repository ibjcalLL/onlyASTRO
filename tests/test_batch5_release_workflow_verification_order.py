from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
WORKFLOW=(ROOT/".github"/"workflows"/"android.yml").read_text(encoding="utf-8")

def test_release_verification_steps_precede_artifact_upload():
    steps=("Build debug APK","Verify APK signature and checksum",
           "Audit APK permissions and manifest protections","name: JyotiSangam-debug-apk")
    positions=[WORKFLOW.index(step) for step in steps]
    assert positions==sorted(positions)
    assert "apksigner" in WORKFLOW
    assert "sha256sum" in WORKFLOW
