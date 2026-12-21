"""Strict adapter boundary for verified Indic legacy encoding tables.

No guessed ISCII/Bijoy byte mappings live here. A codec profile must provide
an audited, injective byte-to-Unicode table before conversion is enabled.
"""
from dataclasses import dataclass
from typing import Mapping
import unicodedata

from core.unicode_text import normalize_unicode


class UnsupportedIndicMappingError(ValueError):
    """Raised when a byte or character has no verified mapping."""


@dataclass(frozen=True)
class CodecProfile:
    name: str
    byte_to_unicode: Mapping[int, str]

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Codec profile name is required.")
        if not isinstance(self.byte_to_unicode, Mapping):
            raise TypeError("byte_to_unicode must be a mapping.")
        reverse = {}
        for byte, value in self.byte_to_unicode.items():
            if not isinstance(byte, int) or isinstance(byte, bool) or not 0x80 <= byte <= 0xFF:
                raise ValueError("Legacy mapping keys must be integers from 0x80 to 0xFF.")
            if not isinstance(value, str) or len(value) != 1:
                raise ValueError("Each mapping value must be exactly one Unicode code point.")
            # Reject malformed scalars and decomposed values up front. ASCII is
            # handled as an invariant identity mapping by the adapter.
            value.encode("utf-8", errors="strict")
            if unicodedata.normalize("NFC", value) != value:
                raise ValueError("Mapping values must already be NFC-normalized.")
            if value in reverse:
                raise ValueError("Mapping is not reversible: duplicate Unicode value.")
            reverse[value] = byte

    @property
    def unicode_to_byte(self):
        return {value: byte for byte, value in self.byte_to_unicode.items()}


def decode_legacy(data, profile: CodecProfile):
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("Legacy input must be bytes-like.")
    output = []
    for offset, byte in enumerate(bytes(data)):
        if byte < 0x80:
            output.append(chr(byte))
            continue
        value = profile.byte_to_unicode.get(byte)
        if value is None:
            raise UnsupportedIndicMappingError(
                f"{profile.name}: unmapped byte 0x{byte:02X} at offset {offset}"
            )
        output.append(value)
    decoded = "".join(output)
    # Do not silently change the meaning of a legacy byte stream by applying
    # Unicode composition across adjacent byte mappings.
    if normalize_unicode(decoded) != decoded:
        raise UnsupportedIndicMappingError(
            f"{profile.name}: byte sequence decodes to non-NFC text"
        )
    return decoded


def encode_legacy(text, profile: CodecProfile):
    source = normalize_unicode(text)
    reverse = profile.unicode_to_byte
    output = bytearray()
    for offset, char in enumerate(source):
        code = ord(char)
        if code < 0x80:
            output.append(code)
            continue
        byte = reverse.get(char)
        if byte is None:
            raise UnsupportedIndicMappingError(
                f"{profile.name}: unmapped U+{code:04X} at character offset {offset}"
            )
        output.append(byte)
    return bytes(output)
