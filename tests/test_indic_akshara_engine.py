import unicodedata

from core.indic_akshara_engine import IndicAksharaEngine


def test_bengali_multilevel_aksharas_and_joiner_are_preserved():
    engine = IndicAksharaEngine("Bengali", language="bn")
    samples = ["ক্ষ্মী", "স্ত্রী", "গুহ", "র‍্যাব", "গৌরী", "ক্যি", "ক্রি", "কর্তৃ"]
    for sample in samples:
        tokens = engine.segment(sample)
        assert "".join(tokens) == unicodedata.normalize("NFC", sample)
    assert "Ya-phala candidate" in engine.analyze_akshara("ক্যি").shaping_features
    assert "ZWJ present: preserve shaping control" in engine.analyze_akshara("র‍্য").shaping_features
    generated = engine.combine(["র", "য"], use_zwj=True)
    assert [ord(ch) for ch in generated] == [0x09B0, 0x200D, 0x09CD, 0x09AF]


def test_bengali_spaces_and_punctuation_are_not_dropped():
    engine = IndicAksharaEngine("Bengali")
    text = "ক্ষ্মী, স্ত্রী।"
    assert "".join(engine.segment(text)) == unicodedata.normalize("NFC", text)
    assert any("split-matra" in item for item in engine.analyze_akshara("কো").shaping_features)
    assert any("split-matra" in item for item in engine.analyze_akshara("কৌ").shaping_features)
    assert "ক্" in engine.segment("ক্")
    assert engine.analyze_akshara("ক্").is_well_formed
    assert any("contextual allograph" in item for item in engine.analyze_akshara("গু").shaping_features)


def test_devanagari_sanskrit_clusters_and_vedic_marks():
    engine = IndicAksharaEngine("Devanagari", language="sa")
    samples = ["कार्त्स्न्यम्", "गुरुः", "द्वन्द्वः", "कर्मण्येवाधिकारस्ते", "अग्नि॒"]
    for sample in samples:
        assert "".join(engine.segment(sample)) == unicodedata.normalize("NFC", sample)
    assert any("Vedic accent" in x for x in engine.analyze_akshara("अग्नि॒").shaping_features)


def test_hindi_and_sanskrit_share_script_but_keep_semantic_language():
    hindi = IndicAksharaEngine("Devanagari", language="hi")
    sanskrit = IndicAksharaEngine("Devanagari", language="sa")
    assert hindi.script == sanskrit.script
    assert hindi.language == "hi"
    assert sanskrit.language == "sa"
    assert "ॠ" in IndicAksharaEngine("Devanagari").segment("ॠ")


def test_combine_emits_logical_unicode_order_not_visual_offsets():
    engine = IndicAksharaEngine("Bengali")
    assert engine.combine(["ক", "র"], vowel_sign="ি") == "ক্রি"
    assert engine.combine(["ক", "য"], vowel_sign="া") == "ক্যা"
    assert engine.combine(["र", "य"], use_zwj=True) == "र्‍य"
