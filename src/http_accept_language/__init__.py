"""HTTP Accept-Language header parsing.

Exports :func:`parse` and :class:`LanguageRange`.
"""

from .core import LanguageRange, parse

__all__ = ["LanguageRange", "parse"]
