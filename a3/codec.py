"""A3 end to end: pack(text, lang) -> bytes and unpack(bytes, lang) -> text. No human in the loop.

A sentence is sent as meaning only when the language module finds exactly one reading that accounts
for every token, and that reading survives render -> parse unchanged. Anything else is sent as
literal text in the source language. A message is all meaning or all literal, never a mix, so a
translated part can never be read without an untranslated part it depends on.

This does not guarantee that a translated message is right. One reading under this grammar is not the
same as the intended reading: see guards.py for sentences that parsed cleanly into a wrong meaning.
"""
import importlib
import re
from . import guards, textmodel, wire
from .concepts import RANK
from .model import Clause, LANGS

_EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2190-\u21FF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]')
_SPLIT = re.compile(r'(?<=[.?!…])\s+|\n+')
_MODS = {}


def lang(code):
    if code not in LANGS:
        raise ValueError('unknown language')
    if code not in _MODS:
        _MODS[code] = importlib.import_module('a3.lang_' + code)
    return _MODS[code]


def available():
    out = []
    for code in LANGS:
        try:
            lang(code); out.append(code)
        except ImportError:
            pass
    return out


def models():
    return textmodel.models(tuple(available()))


def _stable(mod, item):
    """The encoder's self-check: the receiver-side rendering must parse back to the same meaning."""
    s = mod.render(item).strip()
    return mod.parse(s.rstrip('.?!').rstrip(), '?' if s.endswith('?') else '.') == item


def _clauses(mod, body, term):
    """One sentence -> list of items, or None. Tries the whole sentence, then clause splits."""
    whole = mod.parse(body, term)
    if whole is not None:
        return [whole]
    words = '|'.join(sorted(map(re.escape, mod.CONJ), key=len, reverse=True))
    for pattern in (r'\s*[,;:]\s*', r'\s*[,;:]\s*|\s+(?=(?:%s)\s)' % words):
        parts = [p for p in re.split(pattern, body, flags=re.I) if p]
        if len(parts) < 2:
            continue
        items = [mod.parse(p, term if i == len(parts) - 1 else '.') for i, p in enumerate(parts)]
        if all(i is not None for i in items):
            return items
    return None


def analyze(text, code):
    """text -> tuple of items (see model.py)."""
    mod = lang(code)
    items = []
    for seg in _SPLIT.split(text.strip()):
        seg = seg.strip()
        if not seg:
            continue
        found = [e for e in _EMOJI.findall(seg) if e != '\uFE0F']
        body = _EMOJI.sub(' ', seg).strip()
        tail = re.search(r'[.?!…\s]*$', body).group()
        term = '?' if '?' in tail else '!' if '!' in tail else '.' if tail.strip() else ''
        body = body[:len(body) - len(tail)]
        parsed = None
        if all(e in RANK['emoji'] for e in found) and not guards.blocked(code, body):
            parsed = [] if not body else _clauses(mod, body, term)
            if parsed is not None and not all(_stable(mod, i) and not guards.implausible(code, i) for i in parsed):
                parsed = None
            if parsed and _lost_capital(mod, body, parsed):
                parsed = None
        if parsed is None:
            if items and items[-1][0] == 'lit':
                items[-1] = ('lit', code, items[-1][2] + ' ' + seg)
            else:
                items.append(('lit', code, seg))
        else:
            items += parsed + [('emoji', e) for e in found]
    if not items:
        raise ValueError('empty message')
    if any(i[0] == 'lit' for i in items) and any(isinstance(i, Clause) or i[0] == 'intj' for i in items):
        return (('lit', code, ' '.join(text.split())),)     # all or nothing: never a partial translation
    return tuple(items)


_WORD = re.compile(r"[^\W\d_]+")


def _lost_capital(mod, body, parsed):
    """True if a capitalized word inside the sentence was read as an ordinary word. "I will call Bill."
    must not become "I will call bill" (an invoice). The first word of the sentence is not checked."""
    shown = set(_WORD.findall(' '.join(mod.render(i) for i in parsed)))
    return any(w[0].isupper() and w[1:].islower() and len(w) > 1 and w not in shown
               for w in _WORD.findall(body)[1:])


def pack(text, code, translate=True):
    """translate=True keeps a recognised meaning so any receiver reads it in its own language.
    translate=False is for a receiver known to read the sender's language: send whichever is smaller,
    the meaning or the plain text."""
    packet = wire.encode(analyze(text, code), models())
    if not translate:
        plain = wire.encode((('lit', code, ' '.join(text.split())),), models())
        if len(plain) < len(packet):
            return plain
    return packet


def render(items, code):
    mod = lang(code)
    return ' '.join(i[2] if i[0] == 'lit' else i[1] if i[0] == 'emoji' else mod.render(i) for i in items)


def unpack(data, code):
    return render(wire.decode(data, models()), code)


def coverage(items):
    """(semantic sentences, literal segments) for reporting."""
    sem = sum(1 for i in items if isinstance(i, Clause) or i[0] == 'intj')
    return sem, sum(1 for i in items if i[0] == 'lit')
