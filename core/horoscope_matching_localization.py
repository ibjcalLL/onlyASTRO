"""Required report-label coverage for English, Bengali and Hindi."""
LABELS=("overview","score_breakdown","porutham","manglik","regional_convention","limitations")
TRANSLATIONS={"en":{"overview":"Overview","score_breakdown":"Score breakdown","porutham":"Porutham","manglik":"Manglik assessment","regional_convention":"Regional convention","limitations":"Limitations"},"bn":{"overview":"সারসংক্ষেপ","score_breakdown":"স্কোরের বিবরণ","porutham":"পোরুথাম","manglik":"মাঙ্গলিক বিচার","regional_convention":"আঞ্চলিক প্রথা","limitations":"সীমাবদ্ধতা"},"hi":{"overview":"अवलोकन","score_breakdown":"अंक विवरण","porutham":"पोरुथम","manglik":"मांगलिक आकलन","regional_convention":"क्षेत्रीय परंपरा","limitations":"सीमाएँ"}}
def validate_matching_localization(translations=TRANSLATIONS):
 report={}
 for lang in ("en","bn","hi"):
  values=translations.get(lang,{})
  missing=[key for key in LABELS if not str(values.get(key,"")).strip()]
  report[lang]={"complete":not missing,"missing":missing}
 return {"languages":report,"complete":all(x["complete"] for x in report.values())}
