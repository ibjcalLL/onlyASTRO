"""Transparent 2027–2030 planning forecast built on JyotiSangam's existing approximate ephemeris.

Forecasts are reflective/traditional, not scientifically validated predictions. Palm observations
are disclosed as descriptive context only and are never converted into event dates or destiny scores.
"""
from datetime import datetime, timezone
from core.astro_engine import planetary_longitudes, julian_day, sign, ayanamsa
from core.transit_engine import calculate_transit_snapshot, calculate_transit_events

MONTHS = {
 "en":["January","February","March","April","May","June","July","August","September","October","November","December"],
 "bn":["জানুয়ারি","ফেব্রুয়ারি","মার্চ","এপ্রিল","মে","জুন","জুলাই","আগস্ট","সেপ্টেম্বর","অক্টোবর","নভেম্বর","ডিসেম্বর"],
 "hi":["जनवरी","फ़रवरी","मार्च","अप्रैल","मई","जून","जुलाई","अगस्त","सितंबर","अक्टूबर","नवंबर","दिसंबर"]}
TEXT = {
"en":{
"title":"FIVE-YEAR FUTURE GUIDANCE","strong":"STRONG POINTS","weak":"WEAK POINTS","problems":"PROBLEMS TO ADDRESS",
"annual":"ANNUAL OUTLOOK","monthly":"MONTHLY ACTION PLAN","dasha":"CURRENT VIMSHOTTARI PERIOD","window_dasha":"DASHA PERIODS OVER THE SELECTED FORECAST YEARS","transit":"Sidereal transit snapshot (15th, 12:00 UTC)","events_title":"MAJOR SIDEREAL SIGN-INGRESS EVENTS","events_note":"Times are model-derived UTC; retrograde re-entries are listed separately.","event_prefix":"Sign ingress","direct":"direct","retrograde":"retrograde","dasha_context":"Dasha context","consent_note":"Review compatibility and consent; no guaranteed date is implied.","career_label":"Career & job","marriage_label":"Marriage & relationships","business_label":"Business & professional growth","money_label":"Finance","study_label":"Education & skills","travel_label":"Travel & relocation",
"good":"Supportive planning period","mixed":"Mixed period: prepare carefully","care":"Caution: verify details and avoid rushing",
"apply":"Update your CV, tailor applications and submit to suitable openings; track responses and follow up professionally.",
"interview":"Practise role-specific questions, prepare evidence of results and confirm interview logistics.",
"marriage_action":"Have open conversations, assess compatibility and family expectations, and agree on practical next steps. Do not rush consent.",
"business_action":"Validate demand, review costs and contracts, and test on a small scale before committing major capital.",
"money_action":"Build an emergency buffer, review obligations and compare options; avoid borrowing or speculation based only on this report.",
"study_action":"Set a weekly study plan, complete prerequisites and verify application or examination deadlines.",
"travel_action":"Check documents, costs, safety and official requirements before booking or relocating.",
"avoid":"Avoid impulsive resignation, rushed commitments, large speculative spending and treating a forecast as certainty.",
"timing":"Timing is a broad month-level planning signal, not an auspicious muhurta or guaranteed event date.",
"systems":"Astrology transits + birth numerology + user-entered palm observations","palm":"Palmistry: descriptive observations only; no reliable method here can calculate exact future event dates from palm features.",
"remedies":"PERSONALIZED YANTRA & MANTRA GUIDANCE","remedy_note":"Remedies are optional devotional practices linked to the chart's existing traditional candidates. No expensive purchase is required; a printed diagram or respectful mental focus is sufficient.",
"method":"Method note: Astronomy Engine geocentric positions; Lahiri IENA mean ayanamsha (nutation excluded); whole-sign sidereal houses sampled on each month’s 15th at 12:00 UTC. Jupiter, Saturn and Mars sign ingresses are root-refined from daily brackets and shown in UTC. Vimshottari dates use 365.2425-day years. Event-time precision is model-dependent; this is not a muhurta calculator or scientifically validated prediction.",
"disclaimer":"For cultural and reflective use only. Job, marriage, money, health and legal decisions should be based on real-world evidence, consent and qualified professional advice.",
"year":"Year","focus":"Overall focus","actions":"Priority actions","windows":"Most supportive themes","limits":"Use this as a planning prompt, not a promise.",
"personal":"Personal year","monthnum":"Personal month",
"prosperity":"PROSPERITY & PRACTICAL ACTION PLAN","career_action":"Maintain a weekly application/networking target, strengthen one job-relevant skill and track outcomes.","finance_action":"Prepare a monthly budget, build emergency savings and review debt before major commitments.","relationship_action":"Communicate clearly, respect consent and agree on realistic shared plans.","wellbeing_action":"Protect sleep, movement, preventive care and supportive relationships.","spiritual_action":"Choose a simple, affordable and sustainable prayer/meditation routine; no costly purchase, fasting or ritual is required.","yantra_note":"Yantra placement and mantra counts vary by lineage; follow a trusted tradition if desired, and do not treat repetition counts as guaranteed outcomes.","practice":"Simple practice: keep a clean, respectful space; use the yantra as a devotional focus; chant only if comfortable and without pressure to buy ritual items.","purpose":"Purpose: a traditional reminder to cultivate the associated qualities, alongside practical action."},
"bn":{
"title":"পাঁচ বছরের ভবিষ্যৎ নির্দেশনা","strong":"শক্তিশালী দিক","weak":"দুর্বল দিক","problems":"সমাধানযোগ্য সমস্যা",
"annual":"বার্ষিক পর্যালোচনা","monthly":"মাসিক কর্মপরিকল্পনা","dasha":"বর্তমান বিনশোত্তরী দশা","window_dasha":"নির্বাচিত পূর্বাভাসের সময়সীমায় দশার পর্যায়","transit":"নিরয়ণ গোচর অবস্থান (১৫ তারিখ, ১২:০০ UTC)","events_title":"প্রধান নিরয়ণ রাশি-প্রবেশ","events_note":"সময়গুলি মডেল-নির্ভর UTC; বক্রী পুনঃপ্রবেশ আলাদাভাবে দেখানো হয়।","event_prefix":"গোচর প্রবেশ","direct":"মার্গী","retrograde":"বক্রী","dasha_context":"দশার প্রেক্ষাপট","consent_note":"সামঞ্জস্য ও সম্মতি যাচাই করুন; নিশ্চিত তারিখ বোঝায় না।","career_label":"কর্মজীবন ও চাকরি","marriage_label":"বিবাহ ও সম্পর্ক","business_label":"ব্যবসা ও পেশাগত উন্নতি","money_label":"অর্থনীতি","study_label":"শিক্ষা ও দক্ষতা","travel_label":"ভ্রমণ ও স্থানান্তর",
"good":"পরিকল্পনার জন্য সহায়ক সময়","mixed":"মিশ্র সময়: সতর্কভাবে প্রস্তুতি নিন","care":"সতর্কতা: তথ্য যাচাই করুন, তাড়াহুড়ো করবেন না",
"apply":"জীবনবৃত্তান্ত হালনাগাদ করুন, পদের উপযোগী আবেদন জমা দিন, উত্তর নথিবদ্ধ করুন এবং পেশাদারভাবে যোগাযোগ রাখুন।",
"interview":"পদভিত্তিক প্রশ্ন অনুশীলন করুন, কাজের ফলাফলের প্রমাণ প্রস্তুত রাখুন এবং সাক্ষাৎকারের ব্যবস্থা নিশ্চিত করুন।",
"marriage_action":"খোলামেলা আলোচনা করুন, সামঞ্জস্য ও পরিবারের প্রত্যাশা বুঝুন এবং বাস্তবসম্মত পরবর্তী পদক্ষেপ ঠিক করুন। সম্মতি ছাড়া তাড়াহুড়ো করবেন না।",
"business_action":"চাহিদা যাচাই করুন, খরচ ও চুক্তি পর্যালোচনা করুন এবং বড় মূলধন বিনিয়োগের আগে ছোট পরিসরে পরীক্ষা করুন।",
"money_action":"জরুরি সঞ্চয় গড়ুন, দায় পর্যালোচনা করুন এবং বিকল্প তুলনা করুন; এই প্রতিবেদনের ভিত্তিতে ঋণ বা জল্পনামূলক বিনিয়োগ করবেন না।",
"study_action":"সাপ্তাহিক পড়ার পরিকল্পনা করুন, পূর্বশর্ত পূরণ করুন এবং ভর্তি বা পরীক্ষার শেষ তারিখ যাচাই করুন।",
"travel_action":"ভ্রমণ বা স্থানান্তরের আগে নথি, ব্যয়, নিরাপত্তা ও সরকারি নিয়ম যাচাই করুন।",
"avoid":"হঠাৎ চাকরি ছাড়া, তাড়াহুড়ো করে প্রতিশ্রুতি, বড় ঝুঁকিপূর্ণ ব্যয় এবং পূর্বাভাসকে নিশ্চিত ফল মনে করা এড়িয়ে চলুন।",
"timing":"সময় নির্দেশনা মাসভিত্তিক সাধারণ পরিকল্পনা; এটি শুভ মুহূর্ত বা নিশ্চিত ঘটনার তারিখ নয়।",
"systems":"জ্যোতিষের গোচর + জন্মসংখ্যাতত্ত্ব + ব্যবহারকারীর দেওয়া হস্তরেখার পর্যবেক্ষণ","palm":"হস্তরেখা: কেবল বর্ণনামূলক পর্যবেক্ষণ; এখানে হাতের বৈশিষ্ট্য থেকে নির্দিষ্ট ভবিষ্যৎ ঘটনার তারিখ গণনার নির্ভরযোগ্য পদ্ধতি নেই।",
"remedies":"ব্যক্তিগত যন্ত্র ও মন্ত্র নির্দেশনা","remedy_note":"প্রতিকারগুলি বিদ্যমান চার্টভিত্তিক ঐতিহ্যগত প্রার্থনা/ভক্তির ঐচ্ছিক অনুশীলন। ব্যয়বহুল কিছু কেনার প্রয়োজন নেই; মুদ্রিত চিত্র বা মানসিক মনোযোগ যথেষ্ট।",
"method":"পদ্ধতি: Astronomy Engine-এর ভূকেন্দ্রিক অবস্থান, Lahiri IENA mean অয়নাংশ (নিউটেশন বাদ), নিরয়ণ whole-sign গোচর ভাব; প্রতি মাসের ১৫ তারিখ ১২:০০ UTC-তে নমুনা। বৃহস্পতি, শনি ও মঙ্গলের রাশি-প্রবেশ দৈনিক নমুনা থেকে root-refine করে UTC-তে দেখানো হয়। সময়ের নির্ভুলতা মডেল-নির্ভর। এটি মুহূর্ত গণক বা বৈজ্ঞানিকভাবে যাচাইকৃত পূর্বাভাস নয়।",
"disclaimer":"শুধু সাংস্কৃতিক ও আত্মপর্যালোচনার জন্য। চাকরি, বিবাহ, অর্থ, স্বাস্থ্য ও আইনি সিদ্ধান্ত বাস্তব তথ্য, সম্মতি এবং যোগ্য পেশাদার পরামর্শের ভিত্তিতে নিন।",
"year":"বছর","focus":"সামগ্রিক লক্ষ্য","actions":"অগ্রাধিকারমূলক কাজ","windows":"সহায়ক বিষয়","limits":"এটিকে পরিকল্পনার সহায়ক হিসেবে নিন, প্রতিশ্রুতি হিসেবে নয়।",
"personal":"ব্যক্তিগত বছর","monthnum":"ব্যক্তিগত মাস",
"prosperity":"সমৃদ্ধি ও বাস্তব কর্মপরিকল্পনা","career_action":"প্রতি সপ্তাহে চাকরির আবেদন ও যোগাযোগের লক্ষ্য রাখুন, প্রাসঙ্গিক দক্ষতা বাড়ান এবং অগ্রগতি নথিবদ্ধ করুন।","finance_action":"মাসিক বাজেট করুন, জরুরি সঞ্চয় গড়ুন এবং বড় সিদ্ধান্তের আগে ঋণ পর্যালোচনা করুন।","relationship_action":"স্পষ্টভাবে কথা বলুন, সম্মতিকে সম্মান করুন এবং বাস্তবসম্মত যৌথ পরিকল্পনা করুন।","wellbeing_action":"পর্যাপ্ত ঘুম, শরীরচর্চা, প্রতিরোধমূলক স্বাস্থ্যসেবা ও সহায়ক সম্পর্ক বজায় রাখুন।","spiritual_action":"সহজ, সাশ্রয়ী ও নিয়মিত প্রার্থনা বা ধ্যান বেছে নিন; ব্যয়বহুল কেনাকাটা, উপবাস বা আচার বাধ্যতামূলক নয়।","yantra_note":"যন্ত্র স্থাপন ও মন্ত্রজপের সংখ্যা পরম্পরাভেদে আলাদা; চাইলে বিশ্বস্ত পরম্পরা অনুসরণ করুন, তবে জপসংখ্যাকে নিশ্চিত ফল ভাববেন না।","practice":"সহজ অনুশীলন: পরিচ্ছন্ন ও শ্রদ্ধাপূর্ণ স্থান রাখুন; যন্ত্রকে ভক্তির মনোযোগ হিসেবে ব্যবহার করুন; স্বাচ্ছন্দ্য থাকলেই মন্ত্র জপ করুন, কেনাকাটার চাপ নেবেন না।","purpose":"উদ্দেশ্য: বাস্তব পদক্ষেপের পাশাপাশি সংশ্লিষ্ট গুণাবলি চর্চার ঐতিহ্যগত স্মারক।"},
"hi":{
"title":"पाँच-वर्षीय भविष्य मार्गदर्शन","strong":"मजबूत पक्ष","weak":"कमज़ोर पक्ष","problems":"सुधार के क्षेत्र",
"annual":"वार्षिक दृष्टि","monthly":"मासिक कार्य योजना","dasha":"वर्तमान विंशोत्तरी दशा","window_dasha":"चुनी गई पूर्वानुमान अवधि में दशा चरण","transit":"निरयण गोचर स्थिति (15 तारीख, 12:00 UTC)","events_title":"प्रमुख निरयण राशि-प्रवेश","events_note":"समय मॉडल-आधारित UTC है; वक्री पुनःप्रवेश अलग दिखाए गए हैं।","event_prefix":"गोचर प्रवेश","direct":"मार्गी","retrograde":"वक्री","dasha_context":"दशा संदर्भ","consent_note":"अनुकूलता और सहमति जाँचें; कोई निश्चित तिथि नहीं।","career_label":"करियर और नौकरी","marriage_label":"विवाह और संबंध","business_label":"व्यवसाय और पेशेवर विकास","money_label":"वित्त","study_label":"शिक्षा और कौशल","travel_label":"यात्रा और स्थानांतरण",
"good":"योजना बनाने के लिए सहायक अवधि","mixed":"मिश्रित अवधि: सावधानी से तैयारी करें","care":"सावधानी: विवरण जाँचें और जल्दबाज़ी न करें",
"apply":"सीवी अपडेट करें, पद के अनुसार आवेदन भेजें, जवाबों का रिकॉर्ड रखें और पेशेवर ढंग से फॉलो-अप करें।",
"interview":"भूमिका-विशिष्ट प्रश्नों का अभ्यास करें, उपलब्धियों के प्रमाण तैयार रखें और साक्षात्कार की व्यवस्था जाँचें।",
"marriage_action":"खुलकर बात करें, अनुकूलता और परिवार की अपेक्षाएँ समझें तथा व्यावहारिक अगले कदम तय करें। सहमति के बिना जल्दबाज़ी न करें।",
"business_action":"मांग जाँचें, लागत और अनुबंध देखें तथा बड़ी पूँजी लगाने से पहले छोटे स्तर पर परीक्षण करें।",
"money_action":"आपातकालीन बचत बनाएँ, देनदारियाँ देखें और विकल्पों की तुलना करें; केवल इस रिपोर्ट के आधार पर उधार या सट्टा न करें।",
"study_action":"साप्ताहिक अध्ययन योजना बनाएँ, आवश्यक शर्तें पूरी करें और प्रवेश या परीक्षा की अंतिम तिथियाँ जाँचें।",
"travel_action":"यात्रा या स्थानांतरण से पहले दस्तावेज़, लागत, सुरक्षा और आधिकारिक नियम जाँचें।",
"avoid":"आवेग में नौकरी छोड़ना, जल्दबाज़ी में प्रतिबद्धता, बड़ा सट्टात्मक खर्च और पूर्वानुमान को निश्चित मानना टालें।",
"timing":"समय-संकेत व्यापक मासिक योजना है, शुभ मुहूर्त या निश्चित घटना की तारीख नहीं।",
"systems":"ज्योतिषीय गोचर + जन्म अंक-ज्योतिष + उपयोगकर्ता द्वारा दर्ज हस्तरेखा अवलोकन","palm":"हस्तरेखा: केवल वर्णनात्मक अवलोकन; यहाँ हथेली की विशेषताओं से सटीक भविष्य की घटना-तिथियाँ निकालने की विश्वसनीय विधि नहीं है।",
"remedies":"व्यक्तिगत यंत्र और मंत्र मार्गदर्शन","remedy_note":"उपाय मौजूदा कुंडली-आधारित पारंपरिक वैकल्पिक भक्ति अभ्यास हैं। महँगी वस्तु खरीदना आवश्यक नहीं; मुद्रित चित्र या श्रद्धापूर्ण मानसिक ध्यान पर्याप्त है।",
"method":"विधि: Astronomy Engine भू-केंद्रित स्थितियाँ, Lahiri IENA mean अयनांश (न्यूटेशन रहित), निरयण whole-sign गोचर भाव; हर माह की 15 तारीख 12:00 UTC पर नमूना। बृहस्पति, शनि और मंगल के राशि-प्रवेश दैनिक नमूनों से root-refine करके UTC में दिखाए जाते हैं; समय की सटीकता मॉडल पर निर्भर है। विंशोत्तरी तिथियों में 365.2425-दिन वर्ष। यह मुहूर्त गणक या वैज्ञानिक रूप से सत्यापित भविष्यवाणी नहीं है।",
"disclaimer":"केवल सांस्कृतिक और आत्मचिंतन हेतु। नौकरी, विवाह, धन, स्वास्थ्य और कानूनी निर्णय वास्तविक प्रमाण, सहमति और योग्य पेशेवर सलाह पर लें।",
"year":"वर्ष","focus":"समग्र लक्ष्य","actions":"प्राथमिक कार्य","windows":"सहायक विषय","limits":"इसे योजना का संकेत मानें, वादा नहीं।",
"personal":"व्यक्तिगत वर्ष","monthnum":"व्यक्तिगत माह",
"prosperity":"समृद्धि और व्यावहारिक कार्ययोजना","career_action":"हर सप्ताह नौकरी आवेदन और संपर्क का लक्ष्य रखें, उपयोगी कौशल बढ़ाएँ और प्रगति दर्ज करें।","finance_action":"मासिक बजट बनाएँ, आपातकालीन बचत करें और बड़े निर्णयों से पहले ऋण की समीक्षा करें।","relationship_action":"स्पष्ट संवाद करें, सहमति का सम्मान करें और व्यावहारिक साझा योजनाएँ बनाएँ।","wellbeing_action":"नींद, शारीरिक गतिविधि, निवारक स्वास्थ्य देखभाल और सहायक संबंधों का ध्यान रखें।","spiritual_action":"सरल, किफायती और नियमित प्रार्थना या ध्यान चुनें; महँगी खरीद, उपवास या अनुष्ठान अनिवार्य नहीं है।","yantra_note":"यंत्र स्थापना और मंत्र-जप की संख्या परंपरा के अनुसार बदलती है; चाहें तो विश्वसनीय परंपरा अपनाएँ, लेकिन जप संख्या को निश्चित परिणाम न मानें।","practice":"सरल अभ्यास: स्वच्छ और सम्मानपूर्ण स्थान रखें; यंत्र को भक्ति-ध्यान का आधार मानें; सहज हों तभी मंत्र जपें, खरीदारी का दबाव न लें।","purpose":"उद्देश्य: व्यावहारिक प्रयास के साथ संबंधित गुणों को विकसित करने का पारंपरिक स्मरण।"}
}
def _root(n):
    n=abs(int(n))
    while n>9 and n not in (11,22,33): n=sum(int(x) for x in str(n))
    return n
def _personal_year(birth_date, year):
    return _root(sum(int(c) for c in str(year))+birth_date.month+birth_date.day)
def _house(lon, asc):
    return (int(lon // 30) - int(asc // 30)) % 12 + 1


def _transit_snapshot(year, month, asc):
    dt = datetime(year, month, 15, 12, tzinfo=timezone.utc)
    snapshot = calculate_transit_snapshot(dt, asc)
    return snapshot["whole_sign_houses_from_natal_ascendant"]
def _grade(houses, targets, personal):
    score=0
    for planet, house in houses.items():
        if planet=="Jupiter" and house in targets: score+=2
        elif planet=="Saturn" and house in targets: score+=1
        elif planet=="Saturn" and house in (6,8,12): score-=1
    score += 1 if personal in (1,3,5,6,8) else 0
    return score
def _palm_summary(palms, lang):
    if not isinstance(palms, dict) or not palms: return TEXT[lang]["palm"]
    observed=[]
    for hand in ("left","right"):
        values=palms.get(hand,{})
        if not isinstance(values, dict):
            continue
        vals=[f"{k.replace('_',' ')}: {v}" for k,v in values.items()
              if v not in ("not_observed","unclear",None,[], "")]
        if vals: observed.append(hand.title()+": "+", ".join(vals))
    return TEXT[lang]["palm"] + ((" • "+"; ".join(observed)) if observed else "")
def _dasha_context_for_year(dasha, year):
    year_start = datetime(year, 1, 1, tzinfo=timezone.utc)
    year_end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    parts = []
    for maha in dasha.get("mahadashas", []):
        maha_start = datetime.fromisoformat(maha["start_utc"])
        maha_end = datetime.fromisoformat(maha["end_utc"])
        if maha_end <= year_start or maha_start >= year_end:
            continue
        antars = []
        for antar in maha.get("antardashas", []):
            antar_start = datetime.fromisoformat(antar["start_utc"])
            antar_end = datetime.fromisoformat(antar["end_utc"])
            if antar_end > year_start and antar_start < year_end:
                antars.append(antar["lord"])
        parts.append(
            maha["lord"] + ("/" + ",".join(dict.fromkeys(antars)) if antars else "")
        )
    return "; ".join(parts) if parts else "No generated Dasha coverage"


def _format_transit_event(event, lang):
    moment = datetime.fromisoformat(event["moment_utc"]).astimezone(timezone.utc)
    t = TEXT[lang]
    return (
        event["planet"] + ": " + event["from_sign"] + " → " + event["to_sign"]
        + " (" + t[event["direction"]] + ") — "
        + moment.strftime("%d %b %Y %H:%M UTC")
    )


def _jaimini_forecast_lines(chart, lang):
    """Format existing Jaimini layer outputs without inventing calendar dates."""
    layer = ((chart or {}).get("systems") or {}).get("Jaimini-inspired") or {}
    if not layer:
        return []
    labels = {
        "en": ("JAIMINI KARAKA & CHARA DASHA CONTEXT", "Seven-karaka option",
               "Eight-karaka option (Rahu included)", "Chara Dasha sequence offsets", "years"),
        "bn": ("জৈমিনি কারক ও চর দশার প্রেক্ষাপট", "সাত-কারক পদ্ধতি",
               "আট-কারক পদ্ধতি (রাহু-সহ)", "চর দশার ক্রমগত সময়-অফসেট", "বছর"),
        "hi": ("जैमिनि कारक और चर दशा संदर्भ", "सात-कारक विकल्प",
               "आठ-कारक विकल्प (राहु सहित)", "चर दशा क्रमिक समय-अंतराल", "वर्ष"),
    }
    heading, scheme7, scheme8, timeline, unit = labels.get(lang, labels["en"])
    localized = {
        "en": {
            "roles": {}, "planets": {}, "signs": {},
            "forward": "forward", "reverse": "reverse", "unspecified": "unspecified",
        },
        "bn": {
            "roles": {"Atmakaraka": "আত্মকারক", "Amatyakaraka": "অমাত্যকারক",
                      "Bhratrikaraka": "ভ্রাতৃকারক", "Matrikaraka": "মাতৃকারক",
                      "Putrakaraka": "পুত্রকারক", "Gnatikaraka": "জ্ঞাতিকারক",
                      "Darakaraka": "দারাকারক", "PitruKaraka": "পিতৃকারক"},
            "planets": {"Sun": "সূর্য", "Moon": "চন্দ্র", "Mars": "মঙ্গল",
                        "Mercury": "বুধ", "Jupiter": "বৃহস্পতি", "Venus": "শুক্র",
                        "Saturn": "শনি", "Rahu": "রাহু"},
            "signs": dict(zip(("Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra",
                               "Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"),
                              ("মেষ","বৃষ","মিথুন","কর্কট","সিংহ","কন্যা","তুলা",
                               "বৃশ্চিক","ধনু","মকর","কুম্ভ","মীন"))),
            "forward": "সামনের দিকে", "reverse": "বিপরীত দিকে", "unspecified": "অনির্দিষ্ট",
        },
        "hi": {
            "roles": {"Atmakaraka": "आत्मकारक", "Amatyakaraka": "अमात्यकारक",
                      "Bhratrikaraka": "भ्रातृकारक", "Matrikaraka": "मातृकारक",
                      "Putrakaraka": "पुत्रकारक", "Gnatikaraka": "ज्ञातिकारक",
                      "Darakaraka": "दारकारक", "PitruKaraka": "पितृकारक"},
            "planets": {"Sun": "सूर्य", "Moon": "चंद्र", "Mars": "मंगल",
                        "Mercury": "बुध", "Jupiter": "बृहस्पति", "Venus": "शुक्र",
                        "Saturn": "शनि", "Rahu": "राहु"},
            "signs": dict(zip(("Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra",
                               "Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"),
                              ("मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला",
                               "वृश्चिक","धनु","मकर","कुंभ","मीन"))),
            "forward": "आगे की दिशा", "reverse": "उल्टी दिशा", "unspecified": "अनिर्दिष्ट",
        },
    }.get(lang, {})
    def display(mapping, value):
        return mapping.get(str(value), str(value))
    lines = ["", "[b]" + heading + "[/b]"]
    for key, scheme in (("chara_karakas_7", scheme7), ("chara_karakas_8", scheme8)):
        karakas = layer.get(key) or []
        if karakas:
            lines.append("• " + scheme + ": " + "; ".join(
                display(localized.get("roles", {}), row.get("karaka", "")) + " — "
                + display(localized.get("planets", {}), row.get("planet", ""))
                for row in karakas if row.get("karaka") and row.get("planet")
            ))
    dasha = layer.get("chara_dasha") or {}
    periods = dasha.get("periods") or []
    if periods:
        direction = display(localized, dasha.get("direction", "unspecified"))
        lines.append("• " + timeline + " (" + direction + "):")
        for period in periods:
            lines.append(
                "  – " + display(localized.get("signs", {}), period.get("sign", "—")) + ": "
                + str(period.get("duration_years", "—")) + " " + unit
                + " (offset " + str(period.get("period_start_year", "—"))
                + "–" + str(period.get("period_end_year", "—")) + ")"
            )
        lines.append("• " + str(dasha.get("timeline_note", "")))
        lines.append("• " + str(dasha.get("method_note", "")))
    limitations = layer.get("limitations") or []
    lines.extend("• " + str(note) for note in limitations)
    return lines if len(lines) > 2 else []



def build_monthly_forecast_data(chart, birth_date, start_year=None, years=5):
    """Return a structured, gap-checked monthly forecast for 1..10 years.

    This exposes the same transparent whole-sign transit and numerology
    heuristics used by the text report as machine-readable month records.
    It does not convert these heuristic scores into event probabilities.
    """
    from datetime import date

    if not isinstance(chart, dict):
        raise TypeError("chart must be a mapping.")
    if isinstance(years, bool) or not isinstance(years, int):
        raise TypeError("Forecast years must be an integer.")
    if not 1 <= years <= 10:
        raise ValueError("Forecast years must be between 1 and 10.")
    if start_year is None:
        start_year = date.today().year + 1
    if isinstance(start_year, bool) or not isinstance(start_year, int):
        raise TypeError("Forecast start year must be an integer.")
    if not 1900 <= start_year <= 9999 - years:
        raise ValueError("Forecast start year plus duration must end by year 9999.")
    if isinstance(birth_date, str):
        try:
            birth = date.fromisoformat(birth_date)
        except ValueError as exc:
            raise ValueError("birth_date must be an ISO date (YYYY-MM-DD).") from exc
    elif isinstance(birth_date, date):
        birth = birth_date
    else:
        raise TypeError("birth_date must be a date or ISO date string.")

    try:
        ascendant = float(chart["ascendant"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("chart must contain a numeric ascendant longitude.")
    if not __import__("math").isfinite(ascendant):
        raise ValueError("ascendant longitude must be finite.")

    window_start = datetime(start_year, 1, 1, tzinfo=timezone.utc)
    window_end = datetime(start_year + years, 1, 1, tzinfo=timezone.utc)
    events = calculate_transit_events(window_start, window_end)
    events_by_month = {}
    for event in events:
        moment = datetime.fromisoformat(event["moment_utc"])
        events_by_month.setdefault((moment.year, moment.month), []).append(event)

    records = []
    for year in range(start_year, start_year + years):
        personal_year = _personal_year(birth, year)
        for month in range(1, 13):
            houses = _transit_snapshot(year, month, ascendant)
            scores = {
                "career": _grade(houses, (2, 6, 10, 11), personal_year),
                "marriage": _grade(houses, (2, 7, 11), personal_year),
                "business": _grade(houses, (7, 10, 11), personal_year),
                "money": _grade(houses, (2, 8, 11), personal_year),
                "study": _grade(houses, (4, 5, 9), personal_year),
                "travel": _grade(houses, (3, 9, 12), personal_year),
            }
            ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
            top_score = ranked[0][1]
            status = "supportive" if top_score >= 3 else "mixed" if top_score >= 1 else "caution"
            records.append({
                "year": year,
                "month": month,
                "personal_year": personal_year,
                "personal_month": _root(personal_year + month),
                "transit_houses": houses,
                "scores": scores,
                "ranked_themes": [name for name, _ in ranked],
                "status": status,
                "transit_events": events_by_month.get((year, month), []),
            })

    expected = years * 12
    coverage = [(row["year"], row["month"]) for row in records]
    return {
        "start_year": start_year,
        "years": years,
        "expected_months": expected,
        "actual_months": len(records),
        "coverage_complete": len(records) == expected and len(set(coverage)) == expected,
        "method_note": (
            "Whole-sign sidereal transit snapshot on each month's 15th at 12:00 UTC; "
            "career, marriage, business, money, study and travel scores are "
            "transparent heuristic planning indicators, not event probabilities."
        ),
        "months": records,
    }


def build_future_forecast(chart, birth_date, numerology=None, palms=None, remedies=None, lang="en", start_year=None, years=5, forecast_kind="both"):
    """Return up to ten annual summaries and 12 monthly plans per year."""
    from datetime import date
    lang=lang if lang in TEXT else "en"
    if not isinstance(chart, dict):
        raise TypeError("Chart input must be a mapping.")
    if forecast_kind not in ("both", "yearly", "monthly"):
        raise ValueError("forecast_kind must be 'both', 'yearly' or 'monthly'.")
    numerology = numerology if isinstance(numerology, dict) else None
    palms = palms if isinstance(palms, dict) else {}
    remedies = remedies if isinstance(remedies, (list, tuple)) else []
    chart = dict(chart)
    import math
    raw_rows = chart.get("strength_rows", [])
    safe_rows = []
    if isinstance(raw_rows, (list, tuple)):
        for row in raw_rows:
            if not isinstance(row, dict):
                continue
            score = row.get("score", 0)
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score):
                continue
            planet = row.get("planet")
            if not isinstance(planet, str) or not planet.strip():
                continue
            sign_name = row.get("sign")
            house = row.get("house")
            safe_rows.append(dict(
                row,
                planet=planet.strip(),
                sign=sign_name.strip() if isinstance(sign_name, str) and sign_name.strip() else "not supplied",
                house=house if isinstance(house, int) and not isinstance(house, bool) and 1 <= house <= 12 else "not supplied",
                score=score,
            ))
    chart["strength_rows"] = safe_rows
    chart["systems"] = chart.get("systems") if isinstance(chart.get("systems"), dict) else {}
    if isinstance(years, bool) or not isinstance(years, int):
        raise TypeError("Forecast years must be an integer.")
    if not 1 <= years <= 10:
        raise ValueError("Forecast years must be between 1 and 10.")
    if start_year is None:
        start_year = date.today().year + 1
    if isinstance(start_year, bool) or not isinstance(start_year, int):
        raise TypeError("Forecast start year must be an integer.")
    if not 1900 <= start_year <= 9999 - years:
        raise ValueError("Forecast start year plus duration must end by year 9999.")
    forecast_years = range(start_year, start_year + years)
    if isinstance(birth_date, str):
        try:
            birth = date.fromisoformat(birth_date)
        except ValueError as exc:
            raise ValueError("birth_date must be an ISO date (YYYY-MM-DD).") from exc
    elif isinstance(birth_date, date):
        birth = birth_date
    else:
        raise TypeError("birth_date must be a date or ISO date string.")
    t=TEXT[lang]; asc=float(chart.get("ascendant",0))
    if not math.isfinite(asc):
        raise ValueError("chart ascendant must be finite.")
    natal=chart.get("strength_rows",[])
    strong=[r for r in natal if r.get("score",0)>=2][:3]
    weak=[r for r in natal if r.get("score",0)<=-1][:3]
    out=["[b]"+t["title"]+"[/b]"]
    dasha = ((chart.get("systems") or {}).get("Vimshottari Dasha") or {}).get("timeline") or {}
    active_maha = dasha.get("active_mahadasha")
    active_antar = dasha.get("active_antardasha")
    out.extend(["", "[b]" + t["dasha"] + "[/b]"])
    if active_maha:
        out.append("• Mahadasha: " + active_maha["lord"] + " (" + active_maha["start_utc"][:10] + " — " + active_maha["end_utc"][:10] + ")")
    else:
        out.append("• No active Mahadasha in the generated timeline; extend the timeline range if required.")
    if active_antar:
        out.append("• Antardasha: " + active_antar["lord"] + " (" + active_antar["start_utc"][:10] + " — " + active_antar["end_utc"][:10] + ")")
    if dasha.get("limitations"):
        out.append("• " + dasha["limitations"][1])
    out.extend(["", "[b]" + t["window_dasha"] + "[/b]"])
    window_start = datetime(start_year, 1, 1, tzinfo=timezone.utc)
    window_end = datetime(start_year + years, 1, 1, tzinfo=timezone.utc)
    window_periods = 0
    for maha in dasha.get("mahadashas", []):
        maha_start = datetime.fromisoformat(maha["start_utc"])
        maha_end = datetime.fromisoformat(maha["end_utc"])
        if maha_end <= window_start or maha_start >= window_end:
            continue
        window_periods += 1
        out.append("• Mahadasha " + maha["lord"] + ": " +
                   maha["start_utc"][:10] + " — " + maha["end_utc"][:10])
        for antar in maha.get("antardashas", []):
            antar_start = datetime.fromisoformat(antar["start_utc"])
            antar_end = datetime.fromisoformat(antar["end_utc"])
            if antar_end > window_start and antar_start < window_end:
                out.append("  – Antardasha " + antar["lord"] + ": " +
                           antar["start_utc"][:10] + " — " + antar["end_utc"][:10])
    if not window_periods:
        out.append("• Dasha timeline does not cover the selected years; extend the generated timeline.")

    out.extend(_jaimini_forecast_lines(chart, lang))

    transit_events = calculate_transit_events(window_start, window_end)
    events_by_year = {}
    events_by_month = {}
    for event in transit_events:
        event_moment = datetime.fromisoformat(event["moment_utc"])
        events_by_year.setdefault(event_moment.year, []).append(event)
        events_by_month.setdefault((event_moment.year, event_moment.month), []).append(event)
    out.extend(["", "[b]" + t["events_title"] + "[/b]", t["events_note"]])
    if transit_events:
        out.extend("• " + _format_transit_event(event, lang) for event in transit_events)
    else:
        out.append("• No Jupiter, Saturn or Mars sign ingress in the selected window.")

    out.extend(["", "[b]"+t["strong"]+"[/b]"])
    out.extend("• "+r["planet"]+" — "+r["sign"]+", house "+str(r["house"])+": supportive in this simplified natal model." for r in strong)
    if not strong: out.append("• Strengths develop through consistent effort; no standout placement is flagged.")
    out.extend(["","[b]"+t["weak"]+"[/b]"])
    out.extend("• "+r["planet"]+" — "+r["sign"]+", house "+str(r["house"])+": requires deliberate attention." for r in weak)
    if not weak: out.append("• No major weakness is flagged by this simplified model.")
    out.extend(["","[b]"+t["problems"]+"[/b]"])
    out.extend("• "+r["planet"]+" / house "+str(r["house"])+": use care with routines, uncertainty, shared resources or expenses." for r in weak if r["house"] in (6,8,12))
    if not any(r["house"] in (6,8,12) for r in weak): out.append("• Avoid overcommitment; review practical constraints before major decisions.")
    out.extend(["","[b]"+t["systems"]+"[/b]","• "+_palm_summary(palms,lang)])
    if numerology:
        p=numerology.get("Pythagorean",{})
        out.append("• Birth numerology: life path "+str(p.get("life_path","not available"))+"; personal-year cycle shown below.")
    else: out.append("• Birth numerology input unavailable; numerology cycle omitted.")
    if forecast_kind in ("both", "yearly"):
        out.extend(["","[b]"+t["annual"]+"[/b]"])
    yearly={}
    for year in forecast_years:
        py=_personal_year(birth,year)
        month_scores=[]
        for month in range(1,13):
            hs=_transit_snapshot(year,month,asc)
            month_scores.append({
              "career":_grade(hs,(2,6,10,11),py),
              "marriage":_grade(hs,(2,7,11),py),
              "business":_grade(hs,(7,10,11),py),
              "money":_grade(hs,(2,8,11),py),
              "study":_grade(hs,(4,5,9),py),
              "travel":_grade(hs,(3,9,12),py)})
        avg={k:sum(x[k] for x in month_scores)/12 for k in month_scores[0]}
        yearly[year]=(py,avg,month_scores)
        top=sorted(avg.items(),key=lambda x:x[1],reverse=True)
        labels={"career":t["career_label"],"marriage":t["marriage_label"],"business":t["business_label"],"money":t["money_label"],"study":t["study_label"],"travel":t["travel_label"]}
        if forecast_kind in ("both", "yearly"):
            action_map = {
                "career": t["career_action"],
                "marriage": t["relationship_action"],
                "business": t["business_action"],
                "money": t["finance_action"],
                "study": t["study_action"],
                "travel": t["travel_action"],
            }
            year_events = events_by_year.get(year, [])
            event_summary = "; ".join(
                event["planet"] + " " + event["from_sign"] + "→" + event["to_sign"]
                + " (" + event["direction"] + ")"
                for event in year_events
            ) or "No Jupiter/Saturn/Mars sign ingress"
            out.extend(["","[b]"+t["year"]+" "+str(year)+"[/b]","• "+t["personal"]+": "+str(py),
              "• "+t["focus"]+": "+", ".join(labels[k] for k,v in top[:3]),
              "• "+t["dasha_context"]+": "+_dasha_context_for_year(dasha, year),
              "• Major transits: "+event_summary,
              "• "+t["actions"]+": "+" ".join(action_map[k] for k,v in top[:2]),
              "• "+t["limits"]])
    if forecast_kind in ("both", "monthly"):
        out.extend(["","[b]"+t["monthly"]+"[/b]"])
    if forecast_kind in ("both", "monthly"):
        for year in forecast_years:
            py,avg,month_scores=yearly[year]
            for month in range(1,13):
                hs=_transit_snapshot(year,month,asc)
                scores=month_scores[month-1]
                ranked=sorted(scores.items(),key=lambda x:x[1],reverse=True)
                top=ranked[0][0]
                status=t["good"] if scores[top]>=3 else t["mixed"] if scores[top]>=1 else t["care"]
                pm=_root(py+month)
                transit_line = (
                    "• " + t["transit"] + ": Jupiter house " + str(hs.get("Jupiter", "—")) +
                    "; Saturn house " + str(hs.get("Saturn", "—")) +
                    "; Mars house " + str(hs.get("Mars", "—")) + "."
                )
                month_events = events_by_month.get((year, month), [])
                event_lines = [
                    "• " + t["event_prefix"] + ": " + _format_transit_event(event, lang)
                    for event in month_events
                ]
                out.extend(["","[b]"+MONTHS[lang][month-1]+" "+str(year)+"[/b]  •  "+status,
                  transit_line,
                  *event_lines,
                  "• "+t["monthnum"]+": "+str(pm),
                  "• "+t["career_label"]+": "+(t["apply"]+" "+t["interview"] if scores["career"]>=1 else t["interview"]+" "+t["apply"]),
                  "• "+t["marriage_label"]+": "+t["marriage_action"]+" "+t["consent_note"],
                  "• "+t["business_label"]+": "+t["business_action"],
                  "• "+t["money_label"]+": "+t["money_action"],
                  "• "+t["study_label"]+": "+t["study_action"],
                  "• "+t["travel_label"]+": "+t["travel_action"],
                  "• "+t["avoid"]])
    out.extend(["","[b]"+t["remedies"]+"[/b]",t["remedy_note"]])
    for item in (remedies or [])[:3]:
        mantra=item.get("mantra",())
        out.append("• "+str(item.get("planet","Traditional focus"))+" — "+str(item.get("yantra","")))
        if mantra:
            out.extend(["  Mantra (Devanagari): "+str(mantra[0]),
                        "  Bengali: "+str(mantra[1]),
                        "  Roman pronunciation: "+str(mantra[2]),
                        "  Meaning: "+str(mantra[3])])
        out.append("  "+t["practice"])
        out.append("  "+t["purpose"])
    if not remedies: out.append("• No chart-linked remedy candidate was supplied; no remedy has been invented.")
    out.extend(["","[b]"+t["prosperity"]+"[/b]",
        "• "+t["career_action"],"• "+t["finance_action"],"• "+t["relationship_action"],
        "• "+t["wellbeing_action"],"• "+t["spiritual_action"],"• "+t["yantra_note"]])
    out.extend(["","[b]"+t["method"]+"[/b]","",t["timing"],t["disclaimer"]])
    return "\n".join(out)
