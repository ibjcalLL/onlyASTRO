"""Unicode-preserving Indic akshara analysis for Bengali and Devanagari.

This module diagnoses orthographic structure. It deliberately does not synthesize
glyph positions: Android/HarfBuzz and the selected OpenType font perform shaping.
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from typing import List, Optional, Sequence


@dataclass
class AksharaAnalysis:
    surface: str
    script: str
    codepoints: List[str]
    consonants: List[str]
    vowel_signs: List[str]
    modifiers: List[str]
    shaping_features: List[str] = field(default_factory=list)
    is_well_formed: bool = True


@dataclass(frozen=True)
class _Script:
    consonants: frozenset
    independent_vowels: frozenset
    virama: str
    nukta: str
    vowel_signs: frozenset
    modifiers: frozenset
    ra: str
    ya: str


_CONFIG = {
    "Bengali": _Script(
        consonants=frozenset(chr(x) for x in (
            list(range(0x0995, 0x09BA)) + [0x09DC, 0x09DD, 0x09DF, 0x09F0, 0x09F1]
        )),
        independent_vowels=frozenset(chr(x) for x in list(range(0x0985, 0x0995)) + [0x09E0, 0x09E1]),
        virama="\u09CD", nukta="\u09BC",
        vowel_signs=frozenset(chr(x) for x in list(range(0x09BE, 0x09CD)) + [0x09D7]),
        modifiers=frozenset(chr(x) for x in list(range(0x0981, 0x0984)) + [0x09FE]),
        ra="\u09B0", ya="\u09AF",
    ),
    "Devanagari": _Script(
        consonants=frozenset(chr(x) for x in (
            list(range(0x0915, 0x093A)) + list(range(0x0958, 0x0960)) +
            list(range(0x0978, 0x0980))
        )),
        independent_vowels=frozenset(chr(x) for x in (
            list(range(0x0904, 0x0915)) + [0x0960, 0x0961]
        )),
        virama="\u094D", nukta="\u093C",
        vowel_signs=frozenset(chr(x) for x in (
            list(range(0x093E, 0x094D)) + [0x094E, 0x094F, 0x0955, 0x0956, 0x0957, 0x0962, 0x0963]
        )),
        modifiers=frozenset(chr(x) for x in (
            list(range(0x0900, 0x0904)) + [0x093D, 0x0950, 0x0951, 0x0952, 0x0953, 0x0954]
        ) + list(range(0x1CD0, 0x1D00))),
        ra="\u0930", ya="\u092F",
    ),
}


def _is_mark(ch: str) -> bool:
    return unicodedata.category(ch) in ("Mn", "Mc", "Me")


class IndicAksharaEngine:
    """Lossless segmenter and structural analyser for Bengali/Devanagari text."""

    def __init__(self, script: str, language: Optional[str] = None):
        if script not in _CONFIG:
            raise ValueError("script must be 'Bengali' or 'Devanagari'")
        if language and language.lower() not in (
            ("bn", "bengali") if script == "Bengali" else ("hi", "sa", "hindi", "sanskrit")
        ):
            raise ValueError("language does not match selected script")
        self.script = script
        self.language = language
        self.cfg = _CONFIG[script]

    def _is_script_char(self, ch: str) -> bool:
        cp = ord(ch)
        if self.script == "Bengali":
            return 0x0980 <= cp <= 0x09FF or ch in ("\u200C", "\u200D")
        return 0x0900 <= cp <= 0x097F or 0x1CD0 <= cp <= 0x1CFF or ch in ("\u200C", "\u200D")

    def segment(self, text: str) -> List[str]:
        """Return lossless orthographic chunks; whitespace/punctuation are retained.

        A consonant joins following virama-linked consonants, optional nukta,
        vowel signs, combining marks and join controls. Non-script characters
        are emitted as their own tokens, never silently discarded.
        """
        s = unicodedata.normalize("NFC", text)
        out: List[str] = []
        i = 0
        n = len(s)
        while i < n:
            start = i
            ch = s[i]
            if ch.isspace() or not self._is_script_char(ch):
                out.append(ch)
                i += 1
                continue

            if ch in self.cfg.independent_vowels or ch in self.cfg.consonants:
                i += 1
                if ch in self.cfg.consonants and i < n and s[i] == self.cfg.nukta:
                    i += 1
                while i < n:
                    # Combining marks and dependent vowel signs attach to the
                    # current orthographic chunk.
                    if s[i] in self.cfg.vowel_signs or s[i] in self.cfg.modifiers or _is_mark(s[i]):
                        i += 1
                        continue
                    if s[i] in ("\u200C", "\u200D"):
                        i += 1
                        continue
                    # A virama links the next consonant into this akshara.
                    if s[i] == self.cfg.virama:
                        i += 1
                        if i < n and s[i] in ("\u200C", "\u200D"):
                            i += 1
                        if i < n and s[i] in self.cfg.consonants:
                            i += 1
                            if i < n and s[i] == self.cfg.nukta:
                                i += 1
                            continue
                        break
                    break
                out.append(s[start:i])
                continue

            # Retain script marks or controls not attached to a recognized base.
            i += 1
            while i < n and (self._is_script_char(s[i]) and _is_mark(s[i])):
                i += 1
            out.append(s[start:i])
        return out

    def analyze_akshara(self, akshara: str) -> AksharaAnalysis:
        surface = unicodedata.normalize("NFC", akshara)
        # NFD exposes Bengali split-matra components while surface remains NFC.
        decomposed = unicodedata.normalize("NFD", surface)
        cps = [f"U+{ord(ch):04X} ({ch})" for ch in decomposed]
        consonants = [ch for ch in decomposed if ch in self.cfg.consonants]
        vowel_signs = [ch for ch in decomposed if ch in self.cfg.vowel_signs]
        modifiers = [ch for ch in decomposed if ch in self.cfg.modifiers or _is_mark(ch)]
        features: List[str] = []
        vir = self.cfg.virama

        if len(consonants) > 1:
            features.append(f"Conjunct cluster ({len(consonants)} consonants)")
            if surface.startswith(self.cfg.ra + vir):
                features.append("Initial-ra cluster: reph/ra-specific shaping")
            if (vir + self.cfg.ra) in surface:
                features.append("Ra-phala/rakar candidate")
            if self.script == "Bengali" and (vir + self.cfg.ya) in surface:
                features.append("Ya-phala candidate")
            if "\u200D" in surface:
                features.append("ZWJ present: preserve shaping control")
            if "\u200C" in surface:
                features.append("ZWNJ present: preserve shaping control")

        if len(vowel_signs) > 1:
            features.append("Multiple dependent vowel-sign components: validate split/circumgraph sequence")
        if self.script == "Bengali" and any(ch in surface for ch in ("ো", "ৌ")):
            features.append("Bengali O/AU split-matra (NFD components retained for shaping diagnostics)")
        # Diagnostic hints only; exact glyph design and attachment are font-dependent.
        last_consonant = consonants[-1] if consonants else None
        first_vowel = vowel_signs[0] if vowel_signs else None
        allographs = {
            ("Bengali", "গ", "ু"): "Bengali gu u-matra contextual allograph",
            ("Bengali", "শ", "ু"): "Bengali shu u-matra contextual allograph",
            ("Bengali", "হ", "ু"): "Bengali hu u-matra contextual allograph",
            ("Bengali", "র", "ু"): "Bengali ru u-matra contextual allograph",
            ("Bengali", "র", "ূ"): "Bengali ru uu-matra contextual allograph",
            ("Bengali", "হ", "ৃ"): "Bengali hri vocalic-r contextual allograph",
            ("Devanagari", "र", "ु"): "Devanagari ru u-matra contextual allograph",
            ("Devanagari", "र", "ू"): "Devanagari ru uu-matra contextual allograph",
            ("Devanagari", "ह", "ु"): "Devanagari hu u-matra contextual allograph",
            ("Devanagari", "ह", "ू"): "Devanagari hu uu-matra contextual allograph",
            ("Devanagari", "ह", "ृ"): "Devanagari hri vocalic-r contextual allograph",
            ("Devanagari", "द", "ु"): "Devanagari du u-matra contextual allograph",
        }
        allograph = allographs.get((self.script, last_consonant, first_vowel))
        if allograph:
            features.append(allograph + " (font-dependent)")
        if self.script == "Devanagari" and any(0x1CD0 <= ord(ch) <= 0x1CFF or ch in "\u0951\u0952\u0953\u0954" for ch in surface):
            features.append("Sanskrit/Vedic accent mark: verify font coverage and mark positioning")
        if surface.endswith(vir):
            features.append("Dead consonant/halanta")
        if not features:
            features.append("Simple vowel/consonant akshara or retained text token")

        # This is a structural sanity flag, not a full linguistic validator.
        well_formed = bool(surface) and not any(
            surface[i] == vir and surface[i + 1] == vir
            for i in range(len(surface) - 1)
        ) and not surface.endswith(("\u200C", "\u200D"))
        return AksharaAnalysis(
            surface=surface, script=self.script, codepoints=cps,
            consonants=consonants, vowel_signs=vowel_signs,
            modifiers=modifiers, shaping_features=features,
            is_well_formed=well_formed,
        )

    def combine(self, consonants: Sequence[str], vowel_sign: str = "",
                modifier: str = "", use_zwj: bool = False) -> str:
        """Compose a 2+ consonant akshara in logical Unicode order.

        The method supports two-, three-, four- and longer consonant chains.
        It validates input characters but never computes visual glyph offsets;
        the active OpenType shaper positions all vowel-sign components.
        """
        if len(consonants) < 2:
            raise ValueError("a conjunct requires at least two consonants")
        for consonant in consonants:
            if len(consonant) not in (1, 2):
                raise ValueError("each consonant must be one character, optionally followed by nukta")
            base = consonant[0]
            if base not in self.cfg.consonants:
                raise ValueError(f"not a {self.script} consonant: {consonant!r}")
            if len(consonant) == 2 and consonant[1] != self.cfg.nukta:
                raise ValueError("the only supported second character is the script nukta")
        if vowel_sign and any(ch not in self.cfg.vowel_signs for ch in unicodedata.normalize("NFD", vowel_sign)):
            raise ValueError("vowel_sign contains a character outside this script's dependent vowel signs")
        if modifier and any(ch not in self.cfg.modifiers and not _is_mark(ch)
                            for ch in unicodedata.normalize("NFD", modifier)):
            raise ValueError("modifier contains a non-mark character")
        if use_zwj and self.script == "Bengali":
            # Bengali Ra-ZWJ-virama-Ya sequence used for rya rendering.
            joiner = "\\u200D" + self.cfg.virama
        else:
            joiner = self.cfg.virama + ("\\u200D" if use_zwj else "")
        cluster = joiner.join(consonants)
        return unicodedata.normalize("NFC", cluster + vowel_sign + modifier)

    def compose_akshara(self, consonants: Sequence[str], vowel_sign: str = "",
                        modifier: str = "", use_zwj: bool = False) -> str:
        """Explicitly named alias for composing conjunct + vowel + modifier."""
        return self.combine(consonants, vowel_sign, modifier, use_zwj)
