"""Data cleaning utilities for VNDB kana API responses."""
from __future__ import annotations

import re
import unicodedata
from typing import List, Optional


# VNDB descriptions use a small BBCode dialect: [b]..[/b], [i]..[/i],
# [u]..[/u], [s]..[/s], [spoiler]..[/spoiler], and [url=..]label[/url].
_URL_TAG = re.compile(r"\[(?:url(?:=[^\]]*)?|/url)\]", re.I)
_SIMPLE_TAG = re.compile(r"\[/?(?:b|i|u|s|spoiler|quote|code|raw)\]", re.I)


def clean_str(text: str) -> str:
    """Normalise unicode, collapse whitespace, strip."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_or_none(text: Optional[str]) -> Optional[str]:
    """Like :func:`clean_str` but returns ``None`` for empty values."""
    if text is None:
        return None
    val = clean_str(text)
    return val or None


def strip_bbcode(text: Optional[str]) -> str:
    """Strip VNDB BBCode markup from a description, keeping link labels.

    Removes each link tag and each simple formatting tag, also when its pair is
    missing. Newlines are preserved; only intra-line whitespace is
    collapsed.
    """
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    # Without a "]" ahead, each unclosed "[url=" would read the text to its end.
    tagged, bracket, rest = text.rpartition("]")
    text = _URL_TAG.sub("", tagged + bracket) + rest
    text = _SIMPLE_TAG.sub("", text)
    lines = [re.sub(r"[^\S\n]+", " ", ln).strip() for ln in text.split("\n")]
    return "\n".join(lines).strip()


def to_int(value, default: Optional[int] = None) -> Optional[int]:
    """Coerce a value to int, tolerating strings and None."""
    if value is None or value == "":
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        try:
            return int(float(value))
        except (TypeError, ValueError):
            return default


def to_float(value, default: Optional[float] = None) -> Optional[float]:
    """Coerce a value to float, tolerating strings and None."""
    if value is None or value == "":
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def dedupe(items: List[str]) -> List[str]:
    """De-duplicate a string list, case-insensitively, preserving order."""
    seen: set = set()
    out: List[str] = []
    for item in items:
        s = clean_str(item)
        if not s:
            continue
        low = s.lower()
        if low in seen:
            continue
        seen.add(low)
        out.append(s)
    return out
