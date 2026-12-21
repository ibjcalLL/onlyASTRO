"""Script transcription for Sanskrit mantra text in the trilingual UI.

This is script conversion, not translation or a pronunciation guarantee.
Hindi uses Devanagari, so its transcription preserves the source spelling.
Bengali conversion maps Devanagari letters, vowel signs and Sanskrit marks
to their Bengali-script counterparts without changing mantra wording.
"""
from core.unicode_text import normalize_unicode

_DEVANAGARI_TO_BENGALI = {
    "अ":"অ","आ":"আ","इ":"ই","ई":"ঈ","उ":"উ","ऊ":"ঊ","ऋ":"ঋ","ॠ":"ৠ","ऌ":"ঌ","ॡ":"ৡ","ए":"এ","ऐ":"ঐ","ओ":"ও","औ":"ঔ",
    "ा":"া","ि":"ি","ी":"ী","ु":"ু","ू":"ূ","ृ":"ৃ","ॄ":"ৄ","ॢ":"ৢ","ॣ":"ৣ","े":"ে","ै":"ৈ","ो":"ো","ौ":"ৌ","ं":"ং","ँ":"ঁ","ः":"ঃ","्":"্",
    "क":"ক","ख":"খ","ग":"গ","घ":"ঘ","ङ":"ঙ","च":"চ","छ":"ছ","ज":"জ","झ":"ঝ","ञ":"ঞ","ट":"ট","ठ":"ঠ","ड":"ড","ढ":"ঢ","ण":"ণ",
    "त":"ত","थ":"থ","द":"দ","ध":"ধ","न":"ন","प":"প","फ":"ফ","ब":"ব","भ":"ভ","म":"ম","य":"য","र":"র","ल":"ল","व":"ব","श":"শ","ष":"ষ","स":"স","ह":"হ","ळ":"঳",
    "क़":"ক","ख़":"খ","ग़":"গ","ज़":"জ","ड़":"ড়","ढ़":"ঢ়","।":"।","॥":"॥","ऽ":"ঽ","ॐ":"ওঁ",
    "०":"০","१":"১","२":"২","३":"৩","४":"৪","५":"৫","६":"৬","७":"৭","८":"৮","९":"৯",
}

def transcribe_sanskrit(text, target_language):
    """Transcribe Sanskrit Devanagari into Bengali or Hindi script."""
    source = normalize_unicode(str(text or ""))
    code = str(target_language or "").strip().casefold()
    if code == "hi":
        return source
    if code == "bn":
        converted = "".join(_DEVANAGARI_TO_BENGALI.get(char, char) for char in source)
        # Bengali orthography commonly writes post-vocalic Sanskrit ya as য়.
        return converted.replace("ায", "ায়")
    raise ValueError("target_language must be 'bn' or 'hi'")
