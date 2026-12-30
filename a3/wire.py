"""A3 wire format: bit-packed, not byte-aligned. encode(items) -> bytes, decode(bytes) -> items.

Layout (fixed fields; this is the baseline that later rounds will entropy-code):
  version                2 bits, 0
  item, then 1 bit "another item follows"
  Trailing zero bytes are not sent. The decoder reads zeros past the end, and a zero reads as
  "nothing more" in every optional field. The transport must supply the exact length.
  item kind              2 bits: 0 clause, 1 interjection, 2 emoji, 3 literal
Concept codes are prefix codes by table rank: 0+5 bits, 10+8 bits, 11+13 bits.
Numbers: 0+4 bits (0-15), 10+7 bits (16-143), 11+16 bits.
"""
import zlib
from .concepts import TABLES, RANK
from .model import (Clause, NP, ACTS, TENSES, MODALS, CONNS, PERSONS, OBJ_PERSONS, DETS, RELS, UNITS,
                    PERIODS, LANGS, default_subject, validate)

VERSION = 0


class W:
    def __init__(self):
        self.bits = []

    def put(self, value, width):
        if not 0 <= value < (1 << width):
            raise ValueError('field overflow')
        self.bits.extend((value >> i) & 1 for i in range(width - 1, -1, -1))

    def flag(self, b):
        self.bits.append(1 if b else 0)

    def bytes(self):
        b = self.bits + [0] * (-len(self.bits) % 8)
        out = bytes(int(''.join(map(str, b[i:i + 8])), 2) for i in range(0, len(b), 8))
        return out.rstrip(b'\x00') or b'\x00'      # trailing zero bytes are implied, never sent


class R:
    def __init__(self, data):
        self.bits = [(byte >> i) & 1 for byte in data for i in range(7, -1, -1)]
        self.pos = 0

    def get(self, width):
        if self.pos + width > len(self.bits):
            self.bits.extend([0] * (self.pos + width - len(self.bits)))   # implied zeros past the end
        v = 0
        for b in self.bits[self.pos:self.pos + width]:
            v = (v << 1) | b
        self.pos += width
        return v

    def flag(self):
        return bool(self.get(1))


def put_rank(w, table, key):
    r = RANK[table][key]
    if r < 32:
        w.put(0, 1); w.put(r, 5)
    elif r < 32 + 256:
        w.put(2, 2); w.put(r - 32, 8)
    else:
        w.put(3, 2); w.put(r - 288, 13)


def get_rank(r, table):
    if not r.flag():
        i = r.get(5)
    elif not r.flag():
        i = 32 + r.get(8)
    else:
        i = 288 + r.get(13)
    try:
        return TABLES[table][i]
    except IndexError:
        raise ValueError('unknown concept') from None


def put_num(w, n):
    if n < 16:
        w.put(0, 1); w.put(n, 4)
    elif n < 144:
        w.put(2, 2); w.put(n - 16, 7)
    else:
        w.put(3, 2); w.put(n, 16)


def get_num(r):
    if not r.flag():
        return r.get(4)
    if not r.flag():
        return 16 + r.get(7)
    n = r.get(16)
    if n < 144:
        raise ValueError('non-canonical number')
    return n


def put_bytes(w, data):
    for byte in data:
        w.put(byte, 8)


def get_bytes(r, n):
    return bytes(r.get(8) for _ in range(n))


# value type: 0 noun phrase, 1 name, 2 pronoun, 3 deictic
def put_value(w, v):
    if isinstance(v, NP):
        w.put(0, 2)
        put_rank(w, 'noun', v.head)
        w.put(DETS.index(v.det), 3)
        w.put(min(v.num, 2), 2)
        if v.num >= 2:
            put_num(w, v.num)
        w.flag(v.adj is not None)
        if v.adj is not None:
            put_rank(w, 'adj', v.adj)
    elif v in ('HERE', 'THERE'):
        w.put(3, 2); w.flag(v == 'THERE')
    elif v[0] == 'name':
        raw = v[1].encode('utf8')
        w.put(1, 2); w.put(len(raw) - 1, 5); put_bytes(w, raw)
    else:
        w.put(2, 2); w.put(OBJ_PERSONS.index(v[1]), 3)


def get_value(r):
    t = r.get(2)
    if t == 0:
        head = get_rank(r, 'noun')
        det = DETS[_idx(r.get(3), DETS)]
        num = r.get(2)
        if num == 3:
            raise ValueError('count field')
        if num == 2:
            num = get_num(r)
            if num < 2:
                raise ValueError('non-canonical count')
        adj = get_rank(r, 'adj') if r.flag() else None
        return NP(head, det, num, adj)
    if t == 1:
        try:
            return ('name', get_bytes(r, r.get(5) + 1).decode('utf8'))
        except UnicodeDecodeError:
            raise ValueError('name encoding') from None
    if t == 2:
        return ('pro', OBJ_PERSONS[_idx(r.get(3), OBJ_PERSONS)])
    return 'THERE' if r.flag() else 'HERE'


def _idx(i, table):
    if i >= len(table):
        raise ValueError('field out of range')
    return i


def put_clause(w, c):
    w.flag(c.conn is not None)
    if c.conn is not None:
        w.put(CONNS.index(c.conn), 3)
    w.put(ACTS.index(c.act), 3)
    w.flag(c.pred[0] == 'a')
    put_rank(w, 'adj' if c.pred[0] == 'a' else 'verb', c.pred[1])
    if c.act != 'R':
        w.put(TENSES.index(c.tense), 2)
    if c.act in ('S', 'R'):
        w.flag(c.neg)
    if c.act == 'R':
        w.flag(c.polite)
    elif c.pred[0] == 'v' and c.tense == 'PRES':
        w.flag(c.modal is not None)
        if c.modal is not None:
            w.put(MODALS.index(c.modal), 2)
    if c.act != 'R':
        default = c.subj == default_subject(c.act)
        w.flag(not default)
        if not default:
            w.flag(not isinstance(c.subj, str))
            if isinstance(c.subj, str):
                w.put(PERSONS.index(c.subj), 3)
            else:
                put_value(w, c.subj)
    if c.pred[0] == 'v' and c.pred[1] != 'BE_AT':
        w.flag(c.obj is not None)
        if c.obj is not None:
            put_value(w, c.obj)
    w.put(len(c.pps), 2)
    for rel, v in c.pps:
        w.put(RELS.index(rel), 3)
        put_value(w, v)
    if c.act != 'WHEN':
        t = c.time
        w.flag(t is not None)
        if t is not None:
            w.put(('t', 'in', 'for', 'at').index(t[0]), 2)
            if t[0] == 't':
                put_rank(w, 'time', t[1])
            elif t[0] in ('in', 'for'):
                put_num(w, t[1]); w.put(UNITS.index(t[2]), 2)
            else:
                w.put(t[1] - 1, 4); w.put(PERIODS.index(t[3]), 2)
                if t[2] in (0, 30, 15, 45):
                    w.put(*{0: (0, 1), 30: (2, 2), 15: (6, 3), 45: (14, 4)}[t[2]])
                else:
                    w.put(15, 4); w.put(t[2], 6)
    w.put(len(c.advs), 2)
    for a in c.advs:
        put_rank(w, 'adv', a)


def get_clause(r):
    conn = CONNS[_idx(r.get(3), CONNS)] if r.flag() else None
    act = ACTS[_idx(r.get(3), ACTS)]
    isadj = r.flag()
    pred = ('a', get_rank(r, 'adj')) if isadj else ('v', get_rank(r, 'verb'))
    tense = TENSES[_idx(r.get(2), TENSES)] if act != 'R' else 'PRES'
    neg = r.flag() if act in ('S', 'R') else False
    polite, modal = False, None
    if act == 'R':
        polite = r.flag()
    elif not isadj and tense == 'PRES' and r.flag():
        modal = MODALS[r.get(2)]
    subj = default_subject(act)
    if act == 'R':
        subj = '2S'
    elif r.flag():
        subj = get_value(r) if r.flag() else PERSONS[r.get(3)]
        if subj == default_subject(act):
            raise ValueError('non-canonical subject')
    obj = None
    if not isadj and pred[1] != 'BE_AT' and r.flag():
        obj = get_value(r)
    pps = []
    for _ in range(_idx(r.get(2), (0, 1, 2))):
        rel = RELS[_idx(r.get(3), RELS)]
        pps.append((rel, get_value(r)))
    time = None
    if act != 'WHEN' and r.flag():
        kind = ('t', 'in', 'for', 'at')[r.get(2)]
        if kind == 't':
            time = ('t', get_rank(r, 'time'))
        elif kind in ('in', 'for'):
            n = get_num(r)
            time = (kind, n, UNITS[r.get(2)])
        else:
            hour = r.get(4) + 1
            period = PERIODS[_idx(r.get(2), PERIODS)]
            if not r.flag():
                minute = 0
            elif not r.flag():
                minute = 30
            elif not r.flag():
                minute = 15
            elif not r.flag():
                minute = 45
            else:
                minute = r.get(6)
                if minute in (0, 15, 30, 45):
                    raise ValueError('non-canonical minute')
            time = ('at', hour, minute, period)
    advs = tuple(get_rank(r, 'adv') for _ in range(_idx(r.get(2), (0, 1, 2))))
    return Clause(act, pred, tense, neg, modal, polite, subj, obj, tuple(pps), time, advs, conn)


def _deflate(raw, zdict):
    c = zlib.compressobj(9, zlib.DEFLATED, -15, zdict=zdict) if zdict else zlib.compressobj(9, zlib.DEFLATED, -15)
    return c.compress(raw) + c.flush()


def _inflate(data, zdict):
    d = zlib.decompressobj(-15, zdict=zdict) if zdict else zlib.decompressobj(-15)
    out = d.decompress(data) + d.flush()
    if not d.eof or d.unused_data:
        raise ValueError('literal stream')
    return out


def encode(items, zdicts=None):
    """items: non-empty sequence of valid items. zdicts: optional {lang: bytes} shared dictionaries."""
    zdicts = zdicts or {}
    if not items:
        raise ValueError('empty message')
    w = W()
    w.put(VERSION, 2)
    for n, item in enumerate(items):
        validate(item)
        if n:
            w.flag(True)
        if isinstance(item, Clause):
            w.put(0, 2); put_clause(w, item)
        elif item[0] == 'intj':
            w.put(1, 2); put_rank(w, 'intj', item[1])
        elif item[0] == 'emoji':
            w.put(2, 2); put_rank(w, 'emoji', item[1])
        else:
            _, lang, text = item
            raw = text.encode('utf8')
            packed = _deflate(raw, zdicts.get(lang))
            body = packed if len(packed) < len(raw) else raw
            w.put(3, 2); w.put(LANGS.index(lang), 2); w.flag(body is packed)
            if len(body) < 64:
                w.flag(False); w.put(len(body), 6)
            else:
                w.flag(True); w.put(len(body), 12)
            put_bytes(w, body)
    return w.bytes()


def decode(data, zdicts=None):
    zdicts = zdicts or {}
    if not data or (len(data) > 1 and data[-1] == 0):
        raise ValueError('empty or non-canonical length')
    r = R(data)
    sent = len(r.bits)
    if r.get(2) != VERSION:
        raise ValueError('unknown A3 version')
    items = []
    while True:
        kind = r.get(2)
        if kind == 0:
            item = get_clause(r)
        elif kind == 1:
            item = ('intj', get_rank(r, 'intj'))
        elif kind == 2:
            item = ('emoji', get_rank(r, 'emoji'))
        else:
            lang = LANGS[_idx(r.get(2), LANGS)]
            packed = r.flag()
            n = r.get(12) if r.flag() else r.get(6)
            body = get_bytes(r, n)
            try:
                text = (_inflate(body, zdicts.get(lang)) if packed else body).decode('utf8')
            except (zlib.error, UnicodeDecodeError):
                raise ValueError('literal') from None
            item = ('lit', lang, text)
        items.append(validate(item))
        if not r.flag():
            break                      # stop bit; it and everything after it may be implied zeros
    if any(r.bits[r.pos:sent]):
        raise ValueError('trailing bits')
    return tuple(items)
