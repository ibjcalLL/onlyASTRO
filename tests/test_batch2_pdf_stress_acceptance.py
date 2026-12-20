import tempfile
from pathlib import Path

from core.report_export import export_pdf, validate_pdf_artifact


def test_long_report_export_produces_valid_pdf_container():
    report = "\n".join(
        f"Section {index}: " + ("Detailed forecast content with evidence and interpretation. " * 8)
        for index in range(1, 180)
    )
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "stress-report.pdf"
        export_pdf(
            report,
            {"title": "Long report acceptance", "language": "en"},
            path,
            "en",
        )
        result = validate_pdf_artifact(path)
        assert result["valid_container"] is True
        assert result["size_bytes"] > 10_000
        assert result["visual_review_required"] is True
        assert result["text_extraction_review_required"] is True


def test_native_script_report_exports_remain_structurally_valid():
    reports = {
        "bn": "বাংলা প্রতিবেদন\nজ্যোতিষ, সংখ্যাতত্ত্ব এবং হস্তরেখা",
        "hi": "हिन्दी रिपोर्ट\nज्योतिष, अंक ज्योतिष और हस्तरेखा",
    }
    with tempfile.TemporaryDirectory() as directory:
        for language, text in reports.items():
            path = Path(directory) / f"report-{language}.pdf"
            export_pdf(text, {"language": language}, path, language)
            assert validate_pdf_artifact(path)["valid_container"] is True
