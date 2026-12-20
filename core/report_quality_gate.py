"""Aggregate report content, provenance and Unicode checks."""
from core.report_content_integrity import inspect_report_sections
from core.report_forecast_provenance import validate_forecast_provenance
from core.report_unicode_preflight import inspect_unicode_text
def evaluate_report_quality(sections,required_sections=(),provenance=None):
 content=inspect_report_sections(sections,required_sections)
 unicode_checks={name:inspect_unicode_text(value) for name,value in sections.items()}
 provenance_ok=validate_forecast_provenance(provenance) if provenance is not None else True
 unicode_ok=all(item["ok"] for item in unicode_checks.values())
 return {"ok":content["ok"] and unicode_ok and provenance_ok,"content":content,"unicode":unicode_checks,"provenance_ok":provenance_ok}
