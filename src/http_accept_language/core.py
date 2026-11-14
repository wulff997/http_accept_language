"""Parse Accept-Language headers into weighted language ranges.

The parser follows RFC 7231 section 5.3.5 with two deliberate choices:

* The ``q`` parameter is clamped to ``[0.0, 1.0]``. Values outside that range
  are malformed and the whole entry is dropped rather than silently
  reinterpreted, because a caller that receives a weight it did not ask for
  cannot tell the difference between a bad header and a real preference.
* Ties keep their original order. ``sorted`` is stable, and the caller usually
  wants the server's own ordering to survive when weights are equal.
"""

from __future__ import annotations

from typing import Iterable, List, Tuple

__all__ = ["LanguageRange", "parse"]


class LanguageRange:
    """A single parsed language range.

    ``tag`` is the lowercased language tag exactly as it appeared, or ``"*"``
    for a wildcard. ``quality`` is the q-value in ``[0.0, 1.0]``.
    """

    __slots__ = ("tag", "quality")

    def __init__(self, tag: str, quality: float = 1.0) -> None:
        self.tag = tag
        self.quality = quality

    def __repr__(self) -> str:
        return f"LanguageRange(tag={self.tag!r}, quality={self.quality!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LanguageRange):
            return NotImplemented
        return self.tag == other.tag and self.quality == other.quality

    def __hash__(self) -> int:
        return hash((self.tag, self.quality))


# Tokens may contain letters, digits, and a small set of separators. RFC 7230
# defines the full token grammar; we accept the subset that appears in real
# language tags and reject anything with whitespace or control characters.
_ALLOWED = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-*")


def _parse_quality(raw: str) -> float:
    """Parse a q-value, returning ``None``-like sentinel on failure.

    The caller treats a negative return as "drop this entry".
    """
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return -1.0
    if value < 0.0 or value > 1.0:
        return -1.0
    return value


def _split_entry(entry: str) -> Tuple[str, float]:
    """Split one comma-delimited entry into a tag and quality.

    Returns ``(tag, -1.0)`` when the entry is malformed. The tag is lowercased
    so that later matching against a request's own language list is
    case-insensitive, which is what RFC 7231 requires for language tags.
    """
    parts = entry.split(";")
    tag = parts[0].strip()
    if not tag or not set(tag) <= _ALLOWED:
        return ("", -1.0)
    tag = tag.lower()
    quality = 1.0
    for param in parts[1:]:
        param = param.strip()
        if not param:
            continue
        if "=" not in param:
            # A bare parameter has no meaning here; RFC 7231 only defines q.
            continue
        key, _, value = param.partition("=")
        if key.strip().lower() != "q":
            continue
        quality = _parse_quality(value.strip())
        if quality < 0.0:
            return ("", -1.0)
        # Only the first q parameter counts; a second one is malformed.
        break
    return (tag, quality)


def parse(header: str) -> List[LanguageRange]:
    """Parse an ``Accept-Language`` header value.

    Malformed entries are dropped rather than raising. An empty or missing
    header yields an empty list, which callers can treat as "no preference".
    The result is sorted by descending quality; equal qualities keep their
    original order.
    """
    if not header:
        return []
    ranges: List[LanguageRange] = []
    for raw in header.split(","):
        raw = raw.strip()
        if not raw:
            continue
        tag, quality = _split_entry(raw)
        if quality < 0.0:
            continue
        ranges.append(LanguageRange(tag, quality))
    ranges.sort(key=lambda r: r.quality, reverse=True)
    return ranges
