"""A3 meaning model: what a message is, and which combinations are legal.

A message is a tuple of items. An item is one of:
  Clause(...)            a predicate with its participants
  ('intj', KEY)          a stock phrase such as OK or THANKS
  ('emoji', CHAR)        one emoji from the shared table
  ('lit', lang, text)    literal source text that could not be encoded as meaning

Values used inside a clause:
  NP(head, det, num, adj)   head is a NOUNS key. num: 0 singular, 1 plural, n>=2 an exact count.
  ('name', text)            a proper name, sent spelled out
  ('pro', person)           a pronoun as object or after a preposition
  'HERE' | 'THERE'          deictic place, only with relation LOC

validate() is the single source of truth for legality. Every language module must be able to
render every valid item, and parse its own rendering back to the identical item.
"""
import random
import re
from typing import NamedTuple
from .concepts import VERBS, NOUNS, ADJS, ADVS, TIMES, INTJS, EMOJI, RANK, NO_REQUEST

LANGS = ('en', 'es', 'fr')
ACTS = ('S', 'Q', 'WHERE', 'WHEN', 'WHAT', 'R', 'LETS')   # statement, yes/no and wh-questions, request, "let's"
TENSES = ('PRES', 'PAST', 'FUT')
MODALS = ('CAN', 'MUST', 'WANT', 'SHOULD')           # MUST means "have to"; it cannot be negated here
CONNS = ('AND', 'BUT', 'SO', 'BECAUSE', 'THEN', 'OR', 'IF')
FRAMES = ('THINK', 'HOPE', 'KNOW', 'SURE')           # "I think / I hope / I know / I am sure that ..."
PERSONS = ('1S', '2S', '3SM', '3SF', 'IT', '1P', '2P', '3P')   # subjects
OBJ_PERSONS = ('1S', '2S', 'IT', '1P', '2P', '3P')             # objects and after prepositions
DETS = ('def', 'indef', 'bare', 'my', 'your', 'our', 'this')
RELS = ('LOC', 'IN', 'NEAR', 'FROM', 'WITH')         # LOC is "at" or "to", chosen by the verb
UNITS = ('MIN', 'HOUR', 'DAY', 'WEEK')
PERIODS = ('N', 'AM', 'PM')                          # N: the sender did not say
NAME_RE = re.compile(r"[^\W\d_][^\W\d_'’-]*")


class NP(NamedTuple):
    head: str
    det: str = 'def'
    num: int = 0
    adj: str | None = None


class Clause(NamedTuple):
    act: str = 'S'
    pred: tuple = ('v', 'GO')       # ('v', VERB) or ('a', ADJ) for "be + adjective"
    tense: str = 'PRES'
    neg: bool = False
    modal: str | None = None
    polite: bool = False
    subj: object = '1S'             # a PERSONS code, an NP, or ('name', text)
    obj: object = None              # None, NP, ('name', text) or ('pro', person)
    pps: tuple = ()                 # up to two (rel, value), sorted by RELS order
    time: tuple | None = None       # ('t', KEY) | ('in', n, unit) | ('for', n, unit) | ('at', hour, minute, period)
    advs: tuple = ()                # up to two ADVS keys, sorted by rank
    conn: str | None = None
    frame: str | None = None        # the speaker's stance on a statement: a FRAMES key


def default_subject(act):
    return '1S' if act == 'S' else '2S'


def _need(ok, why):
    if not ok:
        raise ValueError(why)


def _check_value(v, pro_ok, deictic_ok=False):
    if isinstance(v, NP):
        _need(v.head in RANK['noun'] and v.det in DETS, 'noun phrase')
        _need(type(v.num) is int and 0 <= v.num <= 65535, 'count')
        _need(not (v.det == 'indef' and v.num >= 2), 'indefinite with count')
        _need(v.adj is None or v.adj in RANK['adj'], 'adjective')
    elif isinstance(v, tuple) and len(v) == 2 and v[0] == 'name':
        _need(isinstance(v[1], str) and NAME_RE.fullmatch(v[1]) and v[1][0].isupper()
              and len(v[1].encode('utf8')) <= 32, 'name')
    elif isinstance(v, tuple) and len(v) == 2 and v[0] == 'pro':
        _need(pro_ok and v[1] in OBJ_PERSONS, 'pronoun')
    elif v in ('HERE', 'THERE'):
        _need(deictic_ok, 'deictic')
    else:
        raise ValueError('value')


def validate(item):
    """Raise ValueError unless item is a legal A3 item. Returns the item."""
    if isinstance(item, Clause):
        c = item
        _need(c.act in ACTS and c.tense in TENSES, 'act or tense')
        _need(c.conn is None or c.conn in CONNS, 'connector')
        _need(c.frame is None or (c.frame in FRAMES and c.act == 'S'), 'frame')
        _need(type(c.neg) is bool and type(c.polite) is bool, 'flags')
        kind, key = c.pred
        _need((kind == 'v' and key in RANK['verb']) or (kind == 'a' and key in RANK['adj']), 'predicate')
        if c.act == 'R':
            _need(c.subj == '2S' and c.tense == 'PRES' and c.modal is None, 'request shape')
            _need(not (kind == 'v' and key in NO_REQUEST), 'verb cannot be a request')
        elif c.act == 'LETS':
            _need(c.subj == '1P' and c.tense == 'PRES' and c.modal is None and not c.polite, 'lets shape')
            _need(kind == 'v' and key not in NO_REQUEST and key != 'BE_AT', 'verb cannot follow lets')
        else:
            _need(not c.polite, 'polite outside request')
        _need(not c.neg or c.act in ('S', 'R', 'LETS'), 'negated question')
        if c.modal is not None:
            _need(c.modal in MODALS and kind == 'v' and c.tense == 'PRES', 'modal')
            _need(not (c.modal == 'MUST' and c.neg), 'negated MUST')
        if isinstance(c.subj, str):
            _need(c.subj in PERSONS, 'subject person')
        else:
            _check_value(c.subj, pro_ok=False)
        if c.obj is not None:
            _need(kind == 'v' and key != 'BE_AT', 'object not allowed')
            _check_value(c.obj, pro_ok=True)
            if isinstance(c.obj, tuple) and c.obj[0] == 'pro':
                # "I see us" and "(you) call you all" overlap speaker or addressee: not expressible cleanly.
                _need(not (isinstance(c.subj, str) and c.subj[0] in '12' and c.obj[1][0] == c.subj[0]),
                      'object overlaps subject')
        _need(isinstance(c.pps, tuple) and len(c.pps) <= 2, 'pps')
        rels = [r for r, _ in c.pps]
        _need(all(r in RELS for r in rels) and rels == sorted(set(rels), key=RELS.index), 'pp order')
        for rel, v in c.pps:
            _check_value(v, pro_ok=True, deictic_ok=(rel == 'LOC'))
        if c.pred == ('v', 'BE_AT'):
            _need(bool(c.pps) or c.act == 'WHERE', 'BE_AT needs a place')
        if c.act == 'WHAT':
            _need(kind == 'v' and key != 'BE_AT' and c.obj is None, 'WHAT shape')
        if c.act == 'WHERE':
            _need(kind == 'v' and not any(r in ('LOC', 'IN', 'NEAR') for r in rels), 'WHERE shape')
        if c.time is not None:
            _need(c.act != 'WHEN', 'WHEN with time')
            t = c.time
            if t[0] == 't':
                _need(len(t) == 2 and t[1] in RANK['time'], 'time key')
            elif t[0] in ('in', 'for'):
                _need(len(t) == 3 and type(t[1]) is int and 1 <= t[1] <= 65535 and t[2] in UNITS, 'duration')
            elif t[0] == 'at':
                _need(len(t) == 4 and type(t[1]) is int and 1 <= t[1] <= 12 and type(t[2]) is int
                      and 0 <= t[2] <= 59 and t[3] in PERIODS, 'clock')
            else:
                raise ValueError('time')
        _need(isinstance(c.advs, tuple) and len(c.advs) <= 2 and all(a in RANK['adv'] for a in c.advs)
              and list(c.advs) == sorted(set(c.advs), key=RANK['adv'].get), 'adverbs')
    elif isinstance(item, tuple) and len(item) in (2, 3) and item[0] == 'intj':
        _need(item[1] in RANK['intj'], 'interjection')
        if len(item) == 3:                       # addressed to someone by name: "Thanks Ana."
            _need(isinstance(item[2], str) and NAME_RE.fullmatch(item[2]) and item[2][0].isupper()
                  and len(item[2].encode('utf8')) <= 32, 'name')
    elif isinstance(item, tuple) and len(item) == 2 and item[0] == 'emoji':
        _need(item[1] in RANK['emoji'], 'emoji')
    elif isinstance(item, tuple) and len(item) == 3 and item[0] == 'lit':
        _need(item[1] in LANGS and isinstance(item[2], str) and item[2], 'literal')
    else:
        raise ValueError('item')
    return item


SAFE_NAMES = ('Ana', 'Milo', 'José', 'Léa', 'Tomás', 'Kenji')


def random_clause(rng: random.Random):
    """A random valid clause, for round-trip tests. Covers the whole legal space over time."""
    def np():
        det = rng.choice(DETS)
        num = rng.choice([0, 0, 0, 1, rng.randint(2, 40)])
        if det == 'indef' and num >= 2:
            num = 1
        return NP(rng.choice(NOUNS), det, num, rng.choice([None, None, rng.choice(ADJS)]))

    def value(pro, deictic=False):
        r = rng.random()
        if r < 0.55:
            return np()
        if r < 0.75:
            return ('name', rng.choice(SAFE_NAMES))
        if pro and r < 0.9:
            return ('pro', rng.choice(OBJ_PERSONS))
        if deictic:
            return rng.choice(['HERE', 'THERE'])
        return np()

    while True:
        act = rng.choice(ACTS)
        pred = ('a', rng.choice(ADJS)) if rng.random() < 0.2 else ('v', rng.choice(VERBS))
        tense = 'PRES' if act in ('R', 'LETS') else rng.choice(TENSES)
        neg = act in ('S', 'R', 'LETS') and rng.random() < 0.25
        modal = rng.choice(MODALS) if (pred[0] == 'v' and tense == 'PRES' and act not in ('R', 'LETS')
                                       and rng.random() < 0.25) else None
        subj = '2S' if act == 'R' else '1P' if act == 'LETS' else rng.choice(
            [default_subject(act)] * 3 + list(PERSONS) + [np(), ('name', rng.choice(SAFE_NAMES))])
        obj = value(pro=True) if pred[0] == 'v' and rng.random() < 0.55 else None
        rels = sorted(rng.sample(RELS, rng.choice([0, 0, 1, 1, 2])), key=RELS.index)
        pps = tuple((r, value(pro=True, deictic=(r == 'LOC'))) for r in rels)
        t = rng.random()
        time = (None if t < 0.5 else ('t', rng.choice(TIMES)) if t < 0.7
                else (rng.choice(['in', 'for']), rng.choice([1, 2, 5, 15, 30, 45, 300]), rng.choice(UNITS)) if t < 0.85
                else ('at', rng.randint(1, 12), rng.choice([0, 0, 15, 30, 45, 7]), rng.choice(PERIODS)))
        advs = tuple(sorted(rng.sample(ADVS, rng.choice([0, 0, 0, 1, 2])), key=RANK['adv'].get))
        c = Clause(act, pred, tense, neg, modal, act == 'R' and rng.random() < 0.5, subj, obj, pps, time,
                   advs, rng.choice([None] * 5 + list(CONNS)),
                   rng.choice(FRAMES) if act == 'S' and rng.random() < 0.15 else None)
        try:
            return validate(c)
        except ValueError:
            continue


def random_item(rng):
    r = rng.random()
    if r < 0.08:
        return ('intj', rng.choice(INTJS)) + ((rng.choice(SAFE_NAMES),) if rng.random() < 0.3 else ())
    return random_clause(rng)
