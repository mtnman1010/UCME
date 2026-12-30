"""Helpers shared by the language modules.

A language module exposes:
  parse(body, term) -> item | None   one sentence without its final punctuation; term is '.', '?', '!' or ''.
                                     Return None unless exactly one reading consumes every token.
  render(item) -> str                a complete sentence for a Clause or interjection
  CONJ                               {word: CONNS key} for words that may start a clause
  zdict() -> bytes                   shared dictionary for literal fallback text in this language
"""
import re

TOKEN = re.compile(r"\d+(?:[:.,]\d+)?|[^\W\d_]+(?:['’\-][^\W\d_]+)*['’]?|\S")


def tokenize(text):
    """Split into words, numbers (with an optional :mm or decimal part) and single symbols."""
    return TOKEN.findall(text)


def cap(s):
    return s[:1].upper() + s[1:]


def clock(token):
    """'7' or '7:30' -> (hour, minute), else None. Hours 0-23."""
    m = re.fullmatch(r'(\d{1,2})(?::(\d\d))?', token)
    if not m:
        return None
    h, mi = int(m[1]), int(m[2] or 0)
    return (h, mi) if h <= 23 and mi <= 59 else None


def to12(h, period=None):
    """24-hour or 12-hour input -> (hour 1-12, period). period None means the text gave none."""
    if period is not None:
        return (h, period) if 1 <= h <= 12 else None
    if h == 0:
        return 12, 'AM'
    if h > 12:
        return h - 12, 'PM'
    return h, 'N'


def to24(hour, period):
    """(1-12, AM|PM) -> 0-23."""
    return hour % 12 + (12 if period == 'PM' else 0)
