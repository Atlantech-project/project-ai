"""BAPLIE versions, segment tags, qualifiers and issue codes (AI-030).

**Unverified against the SMDG guides.** Every qualifier, position and code value below
follows the AI-023 corpus, CT-12 v1.1 and DEC-28. None has been checked against the SMDG
BAPLIE message implementation guides 2.2.1 and 3.1.1, which are not available (DEC-28
item 7, a blocked sub-item of AI-030). When they are, this module is the place to change.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Final

from edi.records import FullEmpty, Version

# CT-12 v1.1: (version, release, agency) of the UNH message identifier. The association
# code is read but not checked; 2.x files of the D.95B family use the 2.2.1 rules.
MESSAGE_TYPE: Final = "BAPLIE"
SUPPORTED_VERSIONS: Final[Mapping[tuple[str, str, str], Version]] = {
    ("D", "95B", "UN"): "D95B",
    ("D", "13B", "UN"): "D13B",
}

# Segments the parser maps or knowingly ignores. Anything else is UNKNOWN_SEGMENT.
HEADER_TAGS: Final = frozenset(
    {"UNA", "UNB", "UNG", "UNE", "UNH", "UNT", "UNZ", "BGM", "DTM", "RFF", "NAD", "TDT"}
    | {"LOC", "FTX", "CNT"}
)
CONTAINER_TAGS: Final = frozenset(
    {"GID", "GDS", "MEA", "DIM", "TMP", "RNG", "EQD", "EQA", "EQN", "NAD", "DGS", "ATT"}
    | {"CTA", "COM", "HAN"}
)
KNOWN_TAGS: Final = HEADER_TAGS | CONTAINER_TAGS

# Field mapping. The same table is used for D.95B and D.13B (the corpus layouts agree).
VESSEL_TDT_QUALIFIER: Final = "20"
# elements[7] = C222: [0] 8213 identification, [1] 1131 code list qualifier, [2] 3055 agency,
# [3] 8212 name. CT-12 v1.2 (DEC-64, Approved 2026-12-06): [0] is the IMO number only when it is
# exactly seven digits with a valid IMO check digit, whatever 1131 and 3055 say. Otherwise it is
# a call sign only when 1131 is `103` (2.x) or `CALLSIGN` (3.x) and the value, trimmed and
# upper-cased, is 2 to 10 letters or digits and not a placeholder. Neither: no IMO and no call
# sign. The Backend matcher (`BaplieHeader`) reads it the same way.
VESSEL_ID_ELEMENT: Final = 7
VESSEL_NAME_COMPONENT: Final = 3
CALL_SIGN_QUALIFIERS: Final = frozenset({"103", "CALLSIGN"})
_IMO_WEIGHTS: Final = (7, 6, 5, 4, 3, 2)
_IMO: Final = re.compile(r"[0-9]{7}")
_CALL_SIGN: Final = re.compile(r"[A-Z0-9]{2,10}")
# PHP's default `trim` set, and an ASCII-only upper-case: Python's `str.strip()` and `str.upper()`
# are Unicode-aware (a no-break space is trimmed, "ß" becomes "SS"), the Backend's are not.
_PHP_TRIM: Final = " \t\n\r\0\x0b"
_ASCII_UPPER: Final = str.maketrans("abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
# CT-12 v1.2: the discharge voyage is TDT+20 data element 8028 and the loading voyages are the
# header RFF+VON values, both kept as written. A placeholder (or empty) value is ignored, for the
# voyages and the call sign alike, compared after trimming and upper-casing; the same list as the
# Backend matcher.
VOYAGE_ELEMENT: Final = 1  # elements[1] = 8028
LOADING_VOYAGE_QUALIFIER: Final = "VON"  # RFF+VON:<voyage> (C506: 1153, 1154)
PLACEHOLDERS: Final = frozenset({"UNKNOWN", "UNK", "N/A", "NA", "NIL", "NONE", "TBA", "TBN", "TBD"})
STOWAGE_QUALIFIER: Final = "147"
STOWAGE_DIGITS: Final = 7  # BBBRRTT
PORT_QUALIFIERS: Final[Mapping[str, str]] = {"11": "port_of_load", "12": "port_of_discharge"}
WEIGHT_QUALIFIERS: Final = frozenset({"WT", "VGM"})
WEIGHT_UNIT: Final = "KGM"
CONTAINER_QUALIFIER: Final = "CN"
FULL_EMPTY_ELEMENT: Final = 5  # sixth data element of EQD
FULL_EMPTY_CODES: Final[Mapping[str, FullEmpty]] = {"5": "FULL", "4": "EMPTY"}
TEMPERATURE_QUALIFIER: Final = "2"
TEMPERATURE_UNIT: Final = "CEL"
DG_QUALIFIER: Final = "IMD"
OOG_QUALIFIERS: Final[Mapping[str, str]] = {
    "5": "front_cm",
    "6": "back_cm",
    "7": "right_cm",
    "8": "left_cm",
    "13": "height_cm",
}
OOG_UNIT: Final = "CMT"

# Issue codes for reading-the-file problems. UNKNOWN_SEGMENT and UNREADABLE_FILE are
# proposed in CT-24 (docs/followups/contracts-followup.md) and may be renamed.
UNREADABLE_FILE: Final = "UNREADABLE_FILE"
NOT_EDIFACT: Final = "NOT_EDIFACT"
CORRUPTED_SYNTAX: Final = "CORRUPTED_SYNTAX"
WRONG_MESSAGE_TYPE: Final = "WRONG_MESSAGE_TYPE"
UNSUPPORTED_BAPLIE_VERSION: Final = "UNSUPPORTED_BAPLIE_VERSION"
UNKNOWN_SEGMENT: Final = "UNKNOWN_SEGMENT"

MSG_UNREADABLE: Final = "File is empty or cannot be read"
MSG_TRUNCATED: Final = "File is truncated: last segment is unterminated and UNT/UNZ are missing"
MSG_UNTERMINATED: Final = "File is corrupted: last segment is unterminated"
MSG_NO_UNH: Final = "UNH segment is missing"
MSG_NO_UNT: Final = "File is truncated: UNT is missing"
MSG_NO_UNZ: Final = "File is truncated: UNZ is missing"


def _trim_upper(text: str) -> str:
    """Trimmed and upper-cased as the Backend matcher does (PHP `trim`, `strtoupper`): only
    ASCII whitespace and NUL are trimmed and only ASCII letters change case."""
    return text.strip(_PHP_TRIM).translate(_ASCII_UPPER)


def clean(text: str | None) -> str | None:
    """``text`` trimmed and upper-cased, or ``None`` when it is empty or a placeholder."""
    if text is None:
        return None
    value = _trim_upper(text)
    return None if not value or value in PLACEHOLDERS else value


def voyage(text: str | None) -> str | None:
    """A voyage number as written, or ``None`` when it is empty or a placeholder (CT-12 v1.2)."""
    return None if clean(text) is None else text


def is_valid_imo(text: str) -> bool:
    """Seven digits whose last is the IMO check digit (weights 7 to 2, sum mod 10)."""
    if _IMO.fullmatch(text) is None:
        return False
    total = sum(int(digit) * weight for digit, weight in zip(text, _IMO_WEIGHTS, strict=False))
    return total % 10 == int(text[6])


def imo_from_c222(parts: Sequence[str]) -> str | None:
    """The IMO number of C222, whatever its qualifier says, or ``None`` (CT-12 v1.2)."""
    number = parts[0].strip(_PHP_TRIM) if parts else ""
    return number if is_valid_imo(number) else None


def call_sign_from_c222(parts: Sequence[str]) -> str | None:
    """The call sign of C222 when 1131 marks one and it fits `vessels.call_sign` (CT-12 v1.2).

    Call it only when :func:`imo_from_c222` found no IMO number."""
    qualifier = _trim_upper(parts[1]) if len(parts) > 1 else ""
    if qualifier not in CALL_SIGN_QUALIFIERS:
        return None
    value = clean(parts[0])
    return value if value is not None and _CALL_SIGN.fullmatch(value) else None


def msg_unt_count(declared: str, counted: int) -> str:
    return f"UNT segment count {declared} does not match {counted} segments"


def msg_message_count(count: int) -> str:
    return f"File holds {count} messages; one BAPLIE message per file is expected"


NOT_EDIFACT_FOUND_LENGTH: Final = 3
NOT_EDIFACT_FOUND_NONE: Final = "none"


def msg_unsupported(found: str) -> str:
    # CT-12 v1.1 text, used for an unsupported version, a different message type and a
    # non-EDIFACT file. For a non-EDIFACT file <found> is the first 3 characters of the
    # file as read, or "none" when they hold no readable character (user, 2026-11-10).
    return f"Unsupported BAPLIE version: {found}. Supported: SMDG 2.2.1 (D.95B), SMDG 3.1.1 (D.13B)"


def msg_unknown_segment(tag: str) -> str:
    return f"Unknown segment {tag} ignored; valid containers still loaded"
