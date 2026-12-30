"""English parser and renderer for A3.

render() is canonical: one fixed sentence per meaning. parse() accepts that sentence plus common
variants (contractions, progressive, "going to"), and returns None unless exactly one reading
accounts for every token. Nothing is guessed.
"""
from .concepts import MOTION, RANK
from .model import Clause, NP, RELS, CONNS, NAME_RE, validate
from .langbase import tokenize, cap, clock, to12
from . import lex_en as L

LANG = 'en'


# ---------- tables built from lex_en ----------
def _verb(spec):
    words = spec.split()
    forms = words[0].split(',')
    base = forms[0]
    s3 = forms[1] if len(forms) > 1 else (
        base[:-1] + 'ies' if base.endswith('y') and base[-2] not in 'aeiou'
        else base + 'es' if base.endswith(('s', 'sh', 'ch', 'x', 'o')) else base + 's')
    past = forms[2] if len(forms) > 2 else (
        base + 'd' if base.endswith('e') else base[:-1] + 'ied' if base.endswith('y') and base[-2] not in 'aeiou'
        else base + 'ed')
    ing = forms[3] if len(forms) > 3 else (base[:-1] + 'ing' if base.endswith('e') and not base.endswith('ee')
                                           else base + 'ing')
    extra = {w[0]: w[1:] for w in words[1:]}
    return dict(base=base, s3=s3, past=past, ing=ing, part=extra.get('+'), oprep=extra.get('~'), loc=extra.get('@'))


V = {k: _verb(s) for k, s in L.VERB.items()}
VFORM = {}
for _k, _v in V.items():
    if _k != 'BE_AT':
        for _f in ('base', 's3', 'past', 'ing'):
            VFORM.setdefault(_v[_f], []).append((_k, _f))


def _plural(word):
    head, _, last = word.rpartition(' ')
    last = (last[:-1] + 'ies' if last.endswith('y') and last[-2] not in 'aeiou'
            else last + 'es' if last.endswith(('s', 'sh', 'ch', 'x', 'z')) else last + 's')
    return (head + ' ' + last).strip()


NOUN_SG, NOUN_PL = {}, {}
NOUN_SURF = {}                       # tuple of lower-case tokens -> (key, is_plural)
for _k, _s in L.NOUN.items():
    for _n, _w in enumerate(_s.split('/')):
        _sg, _, _pl = _w.partition('|')
        _pl = _pl or _plural(_sg)
        if not _n:
            NOUN_SG[_k], NOUN_PL[_k] = _sg, _pl
        NOUN_SURF[tuple(_sg.lower().split())] = (_k, False)
        NOUN_SURF[tuple(_pl.lower().split())] = (_k, True)
NOUN_MAXLEN = max(map(len, NOUN_SURF))


def _surf(table):
    canon = {k: s.split('/')[0] for k, s in table.items()}
    index = {tuple(w.lower().split()): k for k, s in table.items() for w in s.split('/')}
    return canon, index


ADJ_W, ADJ_SURF = _surf(L.ADJ)
ADV_W, ADV_SURF = _surf(L.ADV)
TIME_W, TIME_SURF = _surf(L.TIME)
INTJ_W = {k: s.split('/')[0] for k, s in L.INTJ.items()}


def _expand(words):
    return tuple(x for w in words for x in L.CONTRACT.get(w, w).split())


INTJ_SURF = {_expand(w.lower().split()): k for k, s in L.INTJ.items() for w in s.split('/')}
FRAME_SURF = {('i', 'think'): 'THINK', ('think',): 'THINK', ('i', 'hope'): 'HOPE', ('hope',): 'HOPE',
              ('i', 'know'): 'KNOW', ('i', 'am', 'sure'): 'SURE'}
TIME_MAXLEN = max(map(len, TIME_SURF))
UNIT_SURF = {}
for _k, _s in L.UNIT.items():
    for _w in _s.split('/'):
        UNIT_SURF[_w] = _k
        UNIT_SURF[_w + 's'] = _k
UNIT_W = {k: s.split('/')[0] for k, s in L.UNIT.items()}
CONJ = {w: k for k, w in L.CONN.items()}

SUBJ_W = {'1S': 'I', '2S': 'you', '3SM': 'he', '3SF': 'she', 'IT': 'it', '1P': 'we', '2P': 'you all', '3P': 'they'}
SUBJ_SURF = {'i': '1S', 'you': '2S', 'he': '3SM', 'she': '3SF', 'it': 'IT', 'we': '1P', 'they': '3P'}
OBJ_W = {'1S': 'me', '2S': 'you', 'IT': 'it', '1P': 'us', '2P': 'you all', '3P': 'them'}
OBJ_SURF = {'me': '1S', 'you': '2S', 'it': 'IT', 'us': '1P', 'them': '3P'}
DET_W = {'def': 'the', 'indef': 'a', 'bare': '', 'my': 'my', 'your': 'your', 'our': 'our', 'this': 'this'}
DET_SURF = {'the': 'def', 'a': 'indef', 'an': 'indef', 'some': 'some', 'my': 'my', 'your': 'your',
            'our': 'our', 'this': 'this', 'these': 'these'}
PREP_W = {'IN': 'in', 'NEAR': 'near', 'FROM': 'from', 'WITH': 'with'}
PREPS = [(('next', 'to'), 'NEAR'), (('close', 'to'), 'NEAR'), (('inside',), 'IN'), (('in',), 'IN'),
         (('near',), 'NEAR'), (('by',), 'NEAR'), (('from',), 'FROM'), (('with',), 'WITH'),
         (('at',), 'LOC'), (('to',), 'LOC')]
BE = {'PRES': {'1S': 'am', '3S': 'is', 'PL': 'are'}, 'PAST': {'1S': 'was', '3S': 'was', 'PL': 'were'}}
BE_SURF = {'am': 'PRES', 'is': 'PRES', 'are': 'PRES', 'was': 'PAST', 'were': 'PAST'}
SEMI = {'have': 'MUST', 'has': 'MUST', 'need': 'MUST', 'needs': 'MUST', 'want': 'WANT', 'wants': 'WANT'}
WH_W = {'WHERE': 'where', 'WHEN': 'when', 'WHAT': 'what'}

KNOWN = set()
for _index in (NOUN_SURF, ADJ_SURF, ADV_SURF, TIME_SURF, INTJ_SURF):
    for _toks in _index:
        KNOWN.update(_toks)
KNOWN.update(VFORM, UNIT_SURF, CONJ, SUBJ_SURF, OBJ_SURF, DET_SURF, BE_SURF, SEMI, L.NUMWORD, L.CONTRACT,
             (w for p, _ in PREPS for w in p),
             'be will do does did not can should going to please here there all am pm where when what'.split(),
             'let us think hope know sure that would how'.split())


def _verbish(word):
    """A bare noun that is also a verb: "Work books ..." must read as a request, so the statement
    is written "Work does book ..."."""
    return any(f == 'base' for _, f in VFORM.get(word, ()))


def locprep(vkey):
    return V[vkey]['loc'] or ('to' if vkey in MOTION else 'at')



# ---------- rendering ----------
def _agr(subj):
    if isinstance(subj, str):
        return {'1S': '1S', '3SM': '3S', '3SF': '3S', 'IT': '3S'}.get(subj, 'PL')
    if isinstance(subj, NP) and subj.num >= 1:
        return 'PL'
    return '3S'


def _bare_def(np):
    return np.head in L.BARE_DEF and np.num == 0 and np.adj is None


def r_np(np):
    noun = NOUN_PL[np.head] if np.num >= 1 else NOUN_SG[np.head]
    words = ([str(np.num)] if np.num >= 2 else []) + ([ADJ_W[np.adj]] if np.adj else []) + [noun]
    det = DET_W[np.det]
    if np.det == 'def' and _bare_def(np):
        det = ''
    elif np.det == 'bare' and _bare_def(np):
        det = 'some'
    elif np.det == 'indef':
        det = 'some' if np.num >= 1 else ('an' if words[0][0] in 'aeiou' else 'a')
    elif np.det == 'this' and np.num >= 1:
        det = 'these'
    return ' '.join(([det] if det else []) + words)


def r_value(v, table=OBJ_W):
    if isinstance(v, NP):
        return r_np(v)
    if v in ('HERE', 'THERE'):
        return v.lower()
    return v[1] if v[0] == 'name' else table[v[1]]


def r_time(t):
    if t[0] == 't':
        return TIME_W[t[1]]
    if t[0] in ('in', 'for'):
        return f"{t[0]} {t[1]} {UNIT_W[t[2]]}{'s' if t[1] != 1 else ''}"
    _, h, m, period = t
    return f"at {h}" + (f":{m:02d}" if m else '') + ('' if period == 'N' else ' ' + period.lower())


def render(item):
    if not isinstance(item, Clause):
        validate(item)
        if item[0] != 'intj':
            return item[-1]
        return cap(' '.join((INTJ_W[item[1]],) + item[2:])) + ('?' if item[1] in L.INTJ_Q else '.')
    c = validate(item)
    kind, key = c.pred
    is_be = kind == 'a' or key == 'BE_AT'
    subj = SUBJ_W[c.subj] if isinstance(c.subj, str) else r_value(c.subj)
    agr = _agr(c.subj)
    v = None if is_be else V[key]
    q = c.act in ('Q', 'WHERE', 'WHEN', 'WHAT')
    not_ = ['not'] if c.neg else []
    base = 'be' if is_be else v['base']

    if c.act == 'R':
        head = (['please'] if c.polite else []) + (['do', 'not'] if c.neg else []) + [base]
    elif c.act == 'LETS':
        head = ["let's"] + not_ + [base]
    elif c.modal in ('CAN', 'SHOULD'):
        aux = 'cannot' if c.modal == 'CAN' and c.neg else c.modal.lower()
        tail = ([] if aux == 'cannot' else not_) + [base]
        head = [aux, subj] + tail if q else [subj, aux] + tail
    elif c.modal in ('MUST', 'WANT'):
        semi = 'have' if c.modal == 'MUST' else 'want'
        if q:
            head = ['does' if agr == '3S' else 'do', subj, semi, 'to', base]
        elif c.neg:
            head = [subj, 'does' if agr == '3S' else 'do', 'not', semi, 'to', base]
        else:
            head = [subj, {'have': 'has', 'want': 'wants'}[semi] if agr == '3S' else semi, 'to', base]
    elif c.tense == 'FUT':
        head = ['will', subj, base] if q else [subj, 'will'] + not_ + [base]
    elif is_be:
        be = BE[c.tense][agr]
        head = [be, subj] if q else [subj, be] + not_
    else:
        do = 'did' if c.tense == 'PAST' else 'does' if agr == '3S' else 'do'
        if q:
            head = [do, subj, base]
        elif c.neg:
            head = [subj, do, 'not', base]
        else:
            # "I read" is present or past in writing, so it is said "I do read" or "I did read"
            clash = (c.tense == 'PRES' and agr == '3S' and _verbish(subj.lower()) and (v['s3'],) in NOUN_SURF)
            head = ([subj, do, base] if clash or v['past'] == base and (c.tense == 'PAST' or agr != '3S') else
                    [subj, v['past'] if c.tense == 'PAST' else v['s3'] if agr == '3S' else base])

    words = (([L.CONN[c.conn]] if c.conn else []) + ([L.FRAME[c.frame]] if c.frame else [])
             + ([WH_W[c.act]] if c.act in WH_W else []) + head)
    if kind == 'a':
        words.append(ADJ_W[key])
    if c.obj is not None:
        obj = r_value(c.obj)
        if c.obj == NP('HOME', 'def') and locprep(key) == 'to':
            obj = 'the home'                        # bare "home" after a motion verb means "to home"
        if v['part'] and c.obj[0] == 'pro':
            words += [obj, v['part']]
        else:
            words += ([v['part']] if v['part'] else []) + ([v['oprep']] if v['oprep'] else []) + [obj]
    elif v and v['part']:
        words.append(v['part'])
    loc = 'at' if kind == 'a' else locprep(key)
    for rel, val in c.pps:
        if rel == 'LOC':
            if val in ('HERE', 'THERE'):
                words.append(val.lower())
            elif loc == 'to' and val == NP('HOME', 'def'):
                words.append('home')
            else:
                words += [loc, r_value(val)]
        else:
            words += [PREP_W[rel], r_value(val)]
    if c.time:
        words.append(r_time(c.time))
    words += [ADV_W[a] for a in c.advs]
    return cap(' '.join(words)) + ('?' if q else '.')


# ---------- parsing ----------
class _P:
    def __init__(self, low, orig):
        self.t, self.o, self.n = low, orig, len(low)

    def num(self, j, one_ok=False):
        if j >= self.n:
            return None
        w = self.t[j]
        v = int(w) if w.isdigit() and len(w) <= 5 else L.NUMWORD.get(w)
        if v is None and one_ok and w in ('a', 'an'):
            v = 1
        return v

    def np(self, i):
        t, n, j = self.t, self.n, i
        det, article = None, False
        if j < n and t[j] in DET_SURF:
            det, article = DET_SURF[t[j]], t[j] in ('a', 'an')
            j += 1
        qty = self.num(j)
        if qty is not None:
            j += 1
        for with_adj in (True, False):
            k, adj = j, None
            if with_adj:
                if k < n and (t[k],) in ADJ_SURF and t[k] not in ('near', 'close'):   # those are prepositions here
                    adj = ADJ_SURF[(t[k],)]; k += 1
                else:
                    continue
            for length in range(min(NOUN_MAXLEN, n - k), 0, -1):
                hit = NOUN_SURF.get(tuple(t[k:k + length]))
                if not hit:
                    continue
                head, plural = hit
                if article and (plural or qty is not None):
                    return None
                num = 1 if plural else 0
                if qty is not None:
                    if qty == 1 and not plural and det is None:
                        det = 'indef'
                    elif qty >= 2 and plural:
                        num = qty
                    else:
                        return None
                if det == 'some':
                    d = 'indef' if plural else 'bare'
                elif det == 'these':
                    if not plural:
                        return None
                    d = 'this'
                elif det is None:
                    d = 'def' if head in L.BARE_DEF and num == 0 and adj is None else 'bare'
                else:
                    d = det
                if d == 'indef' and num >= 2 or d == 'this' and det == 'this' and plural:
                    return None
                return NP(head, d, num, adj), k + length
        return None

    def name(self, i):
        o = self.o[i] if i < self.n else None
        if o and o[0].isupper() and self.t[i] not in KNOWN and NAME_RE.fullmatch(o):
            return ('name', o), i + 1
        return None

    def value(self, i, pro):
        if i >= self.n:
            return None
        if pro and self.t[i] in OBJ_SURF:
            if self.t[i:i + 2] == ['you', 'all']:
                return ('pro', '2P'), i + 2
            return ('pro', OBJ_SURF[self.t[i]]), i + 1
        return self.name(i) or self.np(i)

    def subject(self, i):
        if i >= self.n:
            return None
        if self.t[i] in SUBJ_SURF:
            if self.t[i:i + 2] == ['you', 'all']:
                return '2P', i + 2
            return SUBJ_SURF[self.t[i]], i + 1
        return self.value(i, pro=False)

    def time_at(self, j):
        t, n = self.t, self.n
        for length in range(min(TIME_MAXLEN, n - j), 0, -1):
            key = TIME_SURF.get(tuple(t[j:j + length]))
            if key:
                return ('t', key), j + length
        if t[j] in ('in', 'for') and j + 2 < n + 0 and t[j + 2] in UNIT_SURF:
            v = self.num(j + 1, one_ok=True)
            if v is not None and v >= 1:
                return (t[j], v, UNIT_SURF[t[j + 2]]), j + 3
        if t[j] == 'at' and j + 1 < n:
            hm = clock(t[j + 1])
            if hm and not self.np(j + 1):          # "at 7 bridges" is a place, not a time
                period = t[j + 2].upper() if j + 2 < n and t[j + 2] in ('am', 'pm') else None
                hp = to12(hm[0], period)
                if hp:
                    return ('at', hp[0], hm[1], hp[1]), j + (3 if period else 2)
        return None

    def tail(self, j, loc):
        """Everything after the object: prepositional phrases and one time, in any order."""
        t, n, pps, time = self.t, self.n, {}, None
        while j < n:
            r = self.time_at(j)
            if r:
                if time:
                    return None
                time, j = r
                continue
            if t[j] in ('here', 'there'):
                rel, val, j = 'LOC', t[j].upper(), j + 1
            elif t[j] == 'home' and loc == 'to':
                rel, val, j = 'LOC', NP('HOME', 'def'), j + 1
            else:
                for prep, rel in PREPS:
                    if tuple(t[j:j + len(prep)]) == prep:
                        break
                else:
                    return None
                if rel == 'LOC' and prep[0] != loc:
                    return None
                v = self.value(j + len(prep), pro=True)
                if not v:
                    return None
                val, j = v
            if rel in pps:
                return None
            pps[rel] = val
        return tuple(sorted(pps.items(), key=lambda p: RELS.index(p[0]))), time

    def rest(self, j, key):
        """Object and tail after the main verb. Yields (obj, pps, time)."""
        t, n, v = self.t, self.n, V[key]
        part, seen = v['part'], not v['part']
        if part and j < n and t[j] == part:
            j, seen = j + 1, True
        if seen:
            tl = self.tail(j, locprep(key))
            if tl:
                yield (None,) + tl
        m = j
        if v['oprep']:
            if m < n and t[m] == v['oprep']:
                m += 1
            else:
                return
        if m < n and t[m] == 'home' and locprep(key) == 'to':
            return                                  # "go home": a destination, never an object
        val = self.value(m, pro=True)
        if val:
            obj, k = val
            if not seen and k < n and t[k] == part:
                k, seen = k + 1, True
            if seen:
                tl = self.tail(k, locprep(key))
                if tl:
                    yield (obj,) + tl

    def main(self, subj, act, tense, neg, modal, j, form):
        """Main verb at j. form: 'base', 'ing' or 'finite' (tense read from the verb)."""
        if j >= self.n:
            return
        if form == 'base' and self.t[j] == 'be' and modal:
            tl = self.tail(j + 1, 'at')
            if tl:
                yield dict(act=act, pred=('v', 'BE_AT'), tense=tense, neg=neg, modal=modal, subj=subj,
                           pps=tl[0], time=tl[1])
            return
        for key, ftype in VFORM.get(self.t[j], ()):
            if form == 'finite':
                tns = 'PAST' if ftype == 'past' else 'PRES' if ftype in ('base', 's3') else None
                if tns is None:
                    continue
            elif ftype != form:
                continue
            else:
                tns = tense
            for obj, pps, time in self.rest(j + 1, key):
                yield dict(act=act, pred=('v', key), tense=tns, neg=neg, modal=modal, subj=subj, obj=obj,
                           pps=pps, time=time)

    def after_be(self, subj, act, tense, neg, j, progressive=True):
        t, n = self.t, self.n
        if progressive and tense == 'PRES' and t[j:j + 2] == ['going', 'to']:
            yield from self.main(subj, act, 'FUT', neg, None, j + 2, 'base')
        if progressive:
            yield from self.main(subj, act, tense, neg, None, j, 'ing')
        if j < n and (t[j],) in ADJ_SURF:
            tl = self.tail(j + 1, 'at')
            if tl:
                yield dict(act=act, pred=('a', ADJ_SURF[(t[j],)]), tense=tense, neg=neg, subj=subj,
                           pps=tl[0], time=tl[1])
        tl = self.tail(j, 'at')
        if tl:
            yield dict(act=act, pred=('v', 'BE_AT'), tense=tense, neg=neg, subj=subj, pps=tl[0], time=tl[1])

    def clash(self, subj, i):
        return isinstance(subj, NP) and i == 1 and _verbish(self.t[0]) and (self.t[1],) in NOUN_SURF

    def negation(self, j):
        return (True, j + 1) if j < self.n and self.t[j] == 'not' else (False, j)

    def semi(self, j):
        if j + 1 < self.n and self.t[j] in SEMI and self.t[j + 1] == 'to':
            return SEMI[self.t[j]], j + 2
        return None, j

    def statement(self):
        s = self.subject(0)
        if not s or s[1] >= self.n:
            return
        subj, i = s
        w = self.t[i]
        if w in BE_SURF:
            neg, j = self.negation(i + 1)
            yield from self.after_be(subj, 'S', BE_SURF[w], neg, j)
        elif w == 'will':
            neg, j = self.negation(i + 1)
            if j < self.n and self.t[j] == 'be':
                yield from self.after_be(subj, 'S', 'FUT', neg, j + 1, progressive=False)
            else:
                yield from self.main(subj, 'S', 'FUT', neg, None, j, 'base')
        elif w in ('do', 'does', 'did'):
            neg, j = self.negation(i + 1)
            tense = 'PAST' if w == 'did' else 'PRES'
            if neg:
                modal, j2 = self.semi(j)
                if modal:
                    yield from self.main(subj, 'S', tense, True, modal, j2, 'base')
                yield from self.main(subj, 'S', tense, True, None, j, 'base')
            else:
                yield from self.main(subj, 'S', tense, False, None, j, 'base')      # emphatic "I did call"
                if not self.clash(subj, i):
                    yield from self.main(subj, 'S', None, False, None, i, 'finite')  # "do" as the main verb
        elif w in ('can', 'should'):
            neg, j = self.negation(i + 1)
            yield from self.main(subj, 'S', 'PRES', neg, w.upper(), j, 'base')
        else:
            modal, j2 = self.semi(i)
            if modal:
                yield from self.main(subj, 'S', 'PRES', False, modal, j2, 'base')
            if not self.clash(subj, i):
                yield from self.main(subj, 'S', None, False, None, i, 'finite')

    def question(self, act, start):
        if start >= self.n:
            return
        w = self.t[start]
        s = self.subject(start + 1)
        if not s:
            return
        subj, i = s
        if w in BE_SURF:
            yield from self.after_be(subj, act, BE_SURF[w], False, i)
        elif w in ('do', 'does', 'did'):
            tense = 'PAST' if w == 'did' else 'PRES'
            modal, j2 = self.semi(i)
            if modal:
                yield from self.main(subj, act, tense, False, modal, j2, 'base')
            yield from self.main(subj, act, tense, False, None, i, 'base')
        elif w == 'will':
            if i < self.n and self.t[i] == 'be':
                yield from self.after_be(subj, act, 'FUT', False, i + 1, progressive=False)
            else:
                yield from self.main(subj, act, 'FUT', False, None, i, 'base')
        elif w in ('can', 'should'):
            yield from self.main(subj, act, 'PRES', False, w.upper(), i, 'base')

    def lets(self):
        if self.t[:2] == ['let', 'us']:
            neg, j = self.negation(2)
            yield from self.main('1P', 'LETS', 'PRES', neg, None, j, 'base')

    def request(self):
        neg, j = (True, 2) if self.t[:2] == ['do', 'not'] else (False, 0)
        if j < self.n and self.t[j] == 'be':
            for d in self.after_be('2S', 'R', 'PRES', neg, j + 1, progressive=False):
                yield d
        else:
            yield from self.main('2S', 'R', 'PRES', neg, None, j, 'base')


def parse(body, term):
    low, orig = [], []
    for tok in tokenize(body):
        if tok == ',':
            continue
        w = tok.lower().replace('’', "'")
        if w in L.CONTRACT:
            for x in L.CONTRACT[w].split():
                low.append(x); orig.append(None)
        else:
            low.append(w); orig.append(tok)
    if not low:
        return None
    for cut in (len(low), len(low) - 1):          # a stock phrase, alone or addressed to a name
        key = INTJ_SURF.get(tuple(low[:cut])) if cut else None
        name = orig[-1]
        if key and (cut == len(low) or (name and name[0].isupper() and low[-1] not in KNOWN
                                        and NAME_RE.fullmatch(name))):
            if (term == '?') != (key in L.INTJ_Q) and (term == '?' or key == 'REALLY'):
                return None
            return ('intj', key) if cut == len(low) else ('intj', key, name)

    conn = None
    if low[0] in CONJ and len(low) > 1:
        conn = CONJ[low[0]]
        low, orig = low[1:], orig[1:]
    readings = _readings(low, orig, term, conn, None)
    for length in (3, 2, 1):          # "I think (that) ..." also has to fail as a plain sentence
        if tuple(low[:length]) in FRAME_SURF and len(low) > length and term != '?':
            skip = length + (low[length] == 'that' and len(low) > length + 1)
            readings |= _readings(low[skip:], orig[skip:], term, conn, FRAME_SURF[tuple(low[:length])])
            break
    return readings.pop() if len(readings) == 1 else None


def _readings(low, orig, term, conn, frame):
    polite = 'please' in low
    advs, keep = [], []
    i = 0
    while i < len(low):
        if tuple(low[i:i + 2]) in ADV_SURF:
            advs.append(ADV_SURF[tuple(low[i:i + 2])]); i += 2
        elif (low[i],) in ADV_SURF:
            advs.append(ADV_SURF[(low[i],)]); i += 1
        else:
            if low[i] != 'please':
                keep.append(i)
            i += 1
    if len(set(advs)) != len(advs) or len(advs) > 2 or not keep:
        return set()
    p = _P([low[i] for i in keep], [orig[i] for i in keep])
    advs = tuple(sorted(advs, key=RANK['adv'].get))

    if frame:
        found = list(p.statement())
    elif term == '?':
        act = {'where': 'WHERE', 'when': 'WHEN', 'what': 'WHAT'}.get(p.t[0])
        found = list(p.question(act, 1) if act else p.question('Q', 0))
    elif polite:
        found = list(p.request())
    else:
        found = list(p.statement()) + list(p.request()) + list(p.lets())
    readings = set()
    for d in found:
        try:
            readings.add(validate(Clause(**d, advs=advs, conn=conn, frame=frame,
                                         polite=polite and d['act'] == 'R')))
        except ValueError:
            pass
    return readings


# Words that are never names; see guards.py.
from .guards import STOP as _STOP  # noqa: E402
KNOWN.update(_STOP[LANG])
