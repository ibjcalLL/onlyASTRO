"""Device acceptance matrix for Kundali release sign-off."""
REQUIRED_CASES=("open_kundali_dashboard","load_shared_birth_details","generate_all_sections","generate_selected_sections","empty_selection_validation","long_report_pagination","bengali_font_rendering","hindi_font_rendering","pdf_export_and_reopen","offline_birthplace_timezone","rotation_and_resume","low_memory_recovery")
def kundali_android_acceptance(results):
    if not isinstance(results,dict): raise ValueError("Device results must be a mapping.")
    normalized={case:(results.get(case) if results.get(case) in ("passed","failed","not_run") else "not_run") for case in REQUIRED_CASES}
    passed=[k for k,v in normalized.items() if v=="passed"]; failed=[k for k,v in normalized.items() if v=="failed"]; pending=[k for k,v in normalized.items() if v=="not_run"]
    return {"release_ready":not failed and not pending,"passed":passed,"failed":failed,"not_run":pending,"cases":normalized}
