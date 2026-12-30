"""A3 end to end: pack(text, lang) -> bytes and unpack(bytes, lang) -> text. No human in the loop.

A sentence is sent as meaning only when the language module finds exactly one reading that accounts
for every token, and that reading survives render -> parse unchanged. Anything else is sent as
literal text in the source language, so the worst case is "not translated", never "mistranslated".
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
        if parsed is None:
            if items and items[-1][0] == 'lit':
                items[-1] = ('lit', code, items[-1][2] + ' ' + seg)
            else:
                items.append(('lit', code, seg))
        else:
            items += parsed + [('emoji', e) for e in found]
    if not items:
        raise ValueError('empty message')
    return tuple(items)


def pack(text, code):
    return wire.encode(analyze(text, code), models())


def render(items, code):
    mod = lang(code)
    return ' '.join(i[2] if i[0] == 'lit' else i[1] if i[0] == 'emoji' else mod.render(i) for i in items)


def unpack(data, code):
    return render(wire.decode(data, models()), code)


class Conversation:
    """One conversation between devices that both see every message in the same order.

    Each side keeps one Conversation per thread and calls pack() for what it sends and unpack() for
    what it receives. After every message the text models learn its literal parts, so later messages
    in the thread cost fewer bits. Meaning-coded parts are not learned: the receiver never sees their
    source text.

    Conditions: no message may be lost, repeated or reordered between the two sides, or every later
    literal decodes to garbage. The transport or the encryption layer has to guarantee that, for
    example with its message counter. Without that guarantee use pack() and unpack().
    """

    def __init__(self):
        self.models = {code: m.session() for code, m in models().items()}

    def _learn(self, items):
        for item in items:
            if item[0] == 'lit':
                self.models[item[1]].learn(item[2])

    def pack(self, text, code):
        items = analyze(text, code)
        data = wire.encode(items, self.models)
        self._learn(items)
        return data

    def unpack(self, data, code):
        items = wire.decode(data, self.models)
        self._learn(items)
        return render(items, code)


def coverage(items):
    """(semantic sentences, literal segments) for reporting."""
    sem = sum(1 for i in items if isinstance(i, Clause) or i[0] == 'intj')
    return sem, sum(1 for i in items if i[0] == 'lit')
