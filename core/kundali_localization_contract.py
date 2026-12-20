"""Required Kundali section labels for supported report languages."""
SECTION_KEYS=("rashi_d1","navamsa_d9","planetary_positions","lagna","nakshatra_pada","vimshottari_dasha","yogas","bhava_analysis")
LABELS={"en":("Rashi Chart (D1)","Navamsa Chart (D9)","Planetary Positions","Lagna / Ascendant","Nakshatra & Pada","Vimshottari Dasha","Yoga Indications","Bhava Analysis"),"bn":("রাশি কুণ্ডলী (D1)","নবাংশ কুণ্ডলী (D9)","গ্রহের অবস্থান","লগ্ন","নক্ষত্র ও পদ","বিংশোত্তরী দশা","যোগের ইঙ্গিত","ভাব বিশ্লেষণ"),"hi":("राशि कुंडली (D1)","नवांश कुंडली (D9)","ग्रहों की स्थिति","लग्न","नक्षत्र और पद","विंशोत्तरी दशा","योग संकेत","भाव विश्लेषण")}
def kundali_labels(language):
    code=str(language).lower().split("-")[0]
    return dict(zip(SECTION_KEYS,LABELS.get(code,LABELS["en"])))
def audit_kundali_locales():
    errors=[f"{lang} labels are incomplete." for lang,labels in LABELS.items() if len(labels)!=len(SECTION_KEYS) or any(not x.strip() for x in labels)]
    return {"valid":not errors,"errors":errors,"languages":tuple(LABELS)}
