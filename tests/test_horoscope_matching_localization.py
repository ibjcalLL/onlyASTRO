from core.horoscope_matching_localization import LABELS,TRANSLATIONS,validate_matching_localization
def test_all_languages_complete(): assert validate_matching_localization()["complete"]
def test_missing_translation_reported():
 p={"en":TRANSLATIONS["en"],"bn":{},"hi":TRANSLATIONS["hi"]}; r=validate_matching_localization(p)
 assert r["languages"]["bn"]["missing"]==list(LABELS) and not r["complete"]
