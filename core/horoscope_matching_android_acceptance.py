"""Device acceptance checklist for the horoscope matching journey."""
CASES=("bride_groom_profile_entry","birth_place_selection","timezone_and_utc_validation","convention_selection","ashtakoota_or_porutham_display","manglik_explanation","d1_d9_comparison","seventh_house_section","bengali_hindi_font_rendering","long_report_pagination","export_and_history","privacy_and_delete_flow","offline_recovery","talkback_and_large_text","small_and_large_screen_layout")
def evaluate_android_acceptance(results):
 if not isinstance(results,dict): raise ValueError("results must be a mapping")
 rows=[{"case":key,"status":results.get(key,"not_run")} for key in CASES]
 invalid=[r["case"] for r in rows if r["status"] not in ("passed","failed","not_run","blocked")]
 if invalid: raise ValueError(f"invalid statuses for: {invalid}")
 return {"cases":rows,"passed":sum(r["status"]=="passed" for r in rows),"total":len(CASES),"release_ready":all(r["status"]=="passed" for r in rows)}
