"""Spanish parser and renderer for A3.

render() is canonical: one fixed sentence per meaning. parse() accepts that sentence plus common
variants (voy a + infinitive, perfect and progressive, clitic on the infinitive, missing accents on
words other than verbs), and returns None unless exactly one reading accounts for every token.

Canonical choices made so that every meaning has its own sentence:
  * Subject pronouns are dropped for yo, tú, nosotros, vosotros. Third persons are always written
    (él, ella, eso, ellos): a third-person verb with no subject does not say whether it is he, she
    or it, so it is never read as a statement or question. "yo" is also written with forms shared
    with the third person (yo estaba, yo debería), which are not read without a subject either.
  * A bare tú imperative that is also a present form (trae agua = "bring water" or "he/she/it
    brings water") is not read at all. The request is written ¡Trae agua! or with "por favor".
  * The past of states is the imperfect (estaba, era, tenía, quería, necesitaba).
  * People and animals tienen calor / frío and are "bajo"; things están calientes / fríos and are
    "corto".
  * Statements and yes/no questions put the subject first; wh-questions put it after the verb group
    (and after a predicate adjective): ¿Dónde está José?, ¿Cuándo está listo el perro?
  * Objects that are names, or people and animals with a determiner, take the personal "a". Right
    after a motion verb with no object, a destination of that kind takes "hasta" instead, so that
    "llevo a Ana" is always an object. ir, venir and llegar never mark their object, so "voy al
    veterinario" is a destination.
  * LOC is "a" after motion verbs and "en" elsewhere; IN is "dentro de"; FROM is "desde" ("de" is
    part of too many other phrases); NEAR is "cerca de".
  * Object pronouns go before the conjugated verb (te puedo llamar) and are attached to the
    affirmative imperative (llámame).
  * The nosotros form of -ar and -ir verbs is the same in the present and the preterite (llegamos).
    As in peninsular usage it is the past only next to "ayer" or "anoche" (llegamos ayer) and the
    present otherwise; the past is otherwise "hemos llegado", and the present next to "ayer" is
    "estamos llegando".
  * LETS is the nosotros subjunctive: Comamos. Esperémoslo. Quedémonos. No lo esperemos. ("Vamos
    a comer" stays the future "we are going to eat".)
  * Frames: Creo que / Sé que / Estoy seguro de que + the plain statement. Espero que + subjunctive:
    present "espero que Ana venga", past "espero que Ana haya venido", future "espero que Ana vaya
    a venir"; modals pueda / quiera / tenga que / deba + infinitive. The subjunctive is the same
    for yo and él, so "yo" is always written there.
  * LIKE is "gustar": the one who likes is a dative (a Ana le gusta el café, me gustan los perros)
    and the verb agrees with the thing liked. "le" / "les" alone do not say who, so a third
    person is always named: a él le gusta, a ellos les gusta.
  * LOVE is "encantar" in the same pattern for things (me encanta el café) and "amar" for people.
  * TEXT is "mandar un mensaje a": te mando un mensaje, mando un mensaje a Ana. "Mando un mensaje"
    is therefore TEXT, and SEND + a message is "envío un mensaje".
  * RIDE is "montar en": monto en la bici. A place right after it is said with "por" (monto por el
    parque), because "en" there is the thing ridden.
  * After "si" the future is "va a venir" (si Ana va a venir), never "vendrá".
  * A stock phrase said to someone is followed by the name: Gracias, Ana. ¿Cómo estás, Ana?
  * "esta noche" is always the time "tonight"; the noun phrase "this night" is "la noche de hoy".
"""
from .concepts import MOTION, NO_REQUEST, RANK
from .model import Clause, NP, RELS, NAME_RE, SAFE_NAMES, validate
from .langbase import tokenize, cap, clock, to12
from . import lex_es as L

LANG = 'es'

_PLAIN = str.maketrans('áéíóú', 'aeiou')
_ACUTE = dict(zip('aeiou', 'áéíóú'))


def _plain(s):
    return s.translate(_PLAIN)


def _toks(s):
    """Surface string -> tuple of parser tokens (lower case, al/del opened up)."""
    out = []
    for w in s.lower().split():
        out += L.CONTRACT.get(w, w).split()
    return tuple(out)


# ---------- verbs ----------
def _conj(inf):
    """All forms used here. Person order: yo, tú, él, nosotros, vosotros, ellos."""
    irr = L.IRREG.get(inf, {})
    stem, cls = inf[:-2], inf[-2:]
    ar = cls == 'ar'

    def soft(s):                                    # spelling before e: busc- -> busqu-, lleg- -> llegu-
        return s[:-1] + {'c': 'qu', 'g': 'gu', 'z': 'c'}[s[-1]] if ar and s[-1] in 'cgz' else s

    if 'pres' in irr:
        pres = irr['pres'].split()
    else:
        ends = {'ar': 'o as a amos áis an', 'er': 'o es e emos éis en', 'ir': 'o es e imos ís en'}[cls].split()
        strong = stem
        if 'sc' in irr:
            i = stem.rfind('e' if irr['sc'] == 'ie' else 'o')
            strong = stem[:i] + irr['sc'] + stem[i + 1:]
        pres = [(strong if n in (0, 1, 2, 5) else stem) + e for n, e in enumerate(ends)]
        if 'yo' in irr:
            pres[0] = irr['yo']
    p = irr.get('pret')
    if p and ' ' in p:
        pret = p.split()
    elif p:
        pret = [p + e for e in ('e iste o imos isteis ' + ('eron' if p.endswith('j') else 'ieron')).split()]
    elif ar:
        pret = [soft(stem) + 'é'] + [stem + e for e in 'aste ó amos asteis aron'.split()]
    else:
        pret = [stem + e for e in 'í iste ió imos isteis ieron'.split()]
    if 'pret3' in irr:
        pret[2], pret[5] = irr['pret3'].split()
    fut = [irr.get('fut', inf) + e for e in 'é ás á emos éis án'.split()]
    if 'sj' in irr:
        sj = irr['sj'].split()
    else:                                           # present subjunctive, from the yo form
        strong = soft(pres[0][:-1])
        weak = irr['sjw'] if 'sjw' in irr else soft(stem) if 'sc' in irr and 'yo' not in irr else strong
        sj = [(weak if n in (3, 4) else strong) + e
              for n, e in enumerate(('e es e emos éis en' if ar else 'a as a amos áis an').split())]
    impf = irr.get('impf', '').split() or [stem + e for e in (
        'aba abas aba ábamos abais aban' if ar else 'ía ías ía íamos íais ían').split()]
    return dict(inf=inf, pres=pres, pret=pret, fut=fut, impf=impf, imp=irr.get('imp', pres[2]), sj=sj, subj=sj[1],
                ger=irr.get('ger', stem + ('ando' if ar else 'iendo')),
                part=irr.get('part', stem + ('ado' if ar else 'ido')))


def _lemma(spec, key=None, cop=None):
    words = spec.split()
    inf = words[0]
    refl = inf.endswith('se')
    c = _conj(inf[:-2] if refl else inf)
    flags = [w for w in words[1:] if w[0] in '~+-<>']
    return dict(c, key=key, cop=cop, refl=refl, oprep=next((w[1:] for w in flags if w[0] == '~'), None),
                dat='<dat' in flags, thing='+t' in flags, own='+s' in flags, iobj='>a' in flags, notobj=None,
                post=[w for w in words[1:] if w not in flags],
                ocon='+o' if '+o' in words else '-o' if '-o' in words else None,
                amb=c['pres'][3] == c['pret'][3], stative=c['inf'] in L.STATIVE)


V = {k: [_lemma(s.strip(), k) for s in spec.split('|')] for k, spec in L.VERB.items()}
ESTAR, TENER, IR, QUERER = V['BE_AT'][0], V['HAVE'][0], V['GO'][0], V['WANT'][0]
SABER, CONOCER = V['KNOW']
ESTAR['cop'], TENER['cop'] = 'estar', 'tener'      # tener calor / frío
V['ARRIVE'][0]['cop'] = 'llegar'                    # llegar tarde / temprano = be late / early
BARE_OBJ = (IR, V['COME'][0], V['ARRIVE'][0])       # their object never takes the personal "a"
SER, HABER, PODER = _lemma('ser', cop='ser'), _lemma('haber'), _lemma('poder')
COPULA = {'estar': ESTAR, 'ser': SER, 'llegar': V['ARRIVE'][0], 'tener': TENER}
LEMMAS = [lem for lems in V.values() for lem in lems] + [SER]
SHOULD_W = L.SHOULD.split()
SHOULD_SURF = {}
for _i, _w in enumerate(SHOULD_W):
    SHOULD_SURF.setdefault(_w, []).append(_i)

SHOULD_SJ_W = L.SHOULD_SJ.split()
SHOULD_SJ_SURF = {}
for _i, _w in enumerate(SHOULD_SJ_W):
    SHOULD_SJ_SURF.setdefault(_w, []).append(_i)

REFL = ['me', 'te', 'se', 'nos', 'os', 'se']
DAT_CL = ['me', 'te', 'le', 'nos', 'os', 'les']     # a Ana le gusta
DAT_SURF = {w: i for i, w in enumerate(DAT_CL)}
OBJ_CL = {'1S': 'me', '2S': 'te', 'IT': 'lo', '1P': 'nos', '2P': 'os', '3P': 'los'}
CLIT_OBJ = {'me': '1S', 'te': '2S', 'lo': 'IT', 'la': 'IT', 'nos': '1P', 'os': '2P', 'los': '3P', 'las': '3P'}
IOBJ_CL = {'1S': 'me', '2S': 'te', 'IT': 'le', '1P': 'nos', '2P': 'os', '3P': 'les'}       # te mando un mensaje
IOBJ_SURF = {w: k for k, w in IOBJ_CL.items()}
CLITICS = set(CLIT_OBJ) | {'se', 'le', 'les'}
TENSE_OF = {'pres': 'PRES', 'pret': 'PAST', 'fut': 'FUT', 'impf': 'PAST'}


def _nuclei(word):
    """Index of the vowel that would carry the accent, for each syllable."""
    out, cur, strong = [], None, False
    for i, ch in enumerate(word):
        silent = ch == 'u' and i and (word[i - 1] == 'q' or word[i - 1] == 'g' and word[i + 1:i + 2] in ('e', 'i'))
        if ch not in 'aeiou' or silent:
            cur = None
            continue
        s = ch in 'aeo'
        if cur is None or (s and strong):
            out.append(i)
            cur, strong = len(out) - 1, s
        elif s or not strong:
            out[cur], strong = i, s or strong
    return out


def _attach(imp, clitics, force=False):
    """Imperative + enclitics, with the written accent the longer word needs: espera -> espérame."""
    tail = ''.join(clitics)
    if not tail or any(ch in 'áéíóú' for ch in imp):
        return imp + tail
    nuc = _nuclei(imp)
    if len(nuc) == 1 and len(clitics) == 1 and not force:
        return imp + tail                           # ponlo, venme
    i = nuc[-2] if len(nuc) > 1 else nuc[-1]
    return imp[:i] + _ACUTE[imp[i]] + imp[i + 1:] + tail


def _takes_clitic(lem):
    return bool(lem['key']) and lem['key'] != 'BE_AT' and not lem['oprep'] and lem['ocon'] != '-o'


def _clmap(lem):
    """Object pronoun before the verb -> person."""
    return IOBJ_SURF if lem['iobj'] else CLIT_OBJ


FORMS = {}                  # word -> [(lemma, tag, person index or None)]
SJ_FORMS = {}               # present subjunctive -> [(lemma, person index)]
IMPER = {}                  # affirmative imperative, with any enclitics -> [(lemma, [clitics])]
INF_CL = {}                 # infinitive + one enclitic -> [(lemma, clitic)]
for _lem in LEMMAS + [HABER, PODER]:
    for _tag in ('pres', 'pret', 'fut') + ('impf',) * _lem['stative']:
        for _i, _w in enumerate(_lem[_tag]):
            FORMS.setdefault(_w, []).append((_lem, _tag, _i))
    for _tag in ('inf', 'ger', 'part', 'subj'):
        FORMS.setdefault(_lem[_tag], []).append((_lem, _tag, None))
    for _i, _w in enumerate(_lem['sj']):
        SJ_FORMS.setdefault(_w, []).append((_lem, _i))
IMPER_W = {}                # (lemma infinitive, clitics) -> the word
for _lem in LEMMAS:
    _own = ['te'] if _lem['refl'] else []
    if _lem['refl']:
        for _c in set(REFL):
            INF_CL.setdefault(_lem['inf'] + _c, []).append((_lem, _c))
    for _c in [None] + list(_clmap(_lem)) if _takes_clitic(_lem) else [None]:
        if _c and not _lem['refl']:
            INF_CL.setdefault(_lem['inf'] + _c, []).append((_lem, _c))
        if (_lem['key'] in NO_REQUEST and (_c or not _lem['cop'])) or (_c == 'te' and _lem['refl']):
            continue
        _cl = _own + ([_c] if _c else [])
        _w = _attach(_lem['imp'], _cl)
        if _c and any(m['imp'] != _lem['imp'] for m, _ in IMPER.get(_w, ())):   # ve + nos and ven + os: "venos"
            _w = _attach(_lem['imp'], _cl, force=True)
            assert _w not in IMPER
        IMPER.setdefault(_w, []).append((_lem, _cl))
        IMPER_W[_lem['inf'], tuple(_cl)] = _w
# Bare imperatives that are also a present form: "llega" is "arrive!" and "(it) arrives".
COLLIDE = {w for w, _e in IMPER.items() if any(not cl for _, cl in _e)} & {m['pres'][2] for m in LEMMAS}
for _w in [w for w in IMPER if _plain(w) != w]:     # also accept "esperame" for "espérame"
    if _plain(_w) not in FORMS and _plain(_w) not in IMPER:
        IMPER[_plain(_w)] = IMPER[_w]
# "Let's": the nosotros subjunctive, with any pronouns attached (esperémoslo, quedémonos).
LETS_W, LETS_SURF = {}, {}
for _lem in LEMMAS:
    if not _lem['key'] or _lem['key'] in NO_REQUEST or _lem['key'] == 'BE_AT':
        continue
    _base = _lem['sj'][3]
    for _c in [None] + [w for w in _clmap(_lem) if w not in ('me', 'nos')] if _takes_clitic(_lem) else [None]:
        _cl = (['nos'] if _lem['refl'] else []) + ([_c] if _c else [])
        _w = _base
        if _cl:
            _i = len(_base) - 4                     # the stressed vowel of -emos / -amos
            _w = _base[:_i] + _ACUTE[_base[_i]] + (_base[_i + 1:-1] if _lem['refl'] else _base[_i + 1:]) + ''.join(_cl)
        LETS_SURF.setdefault(_w, []).append((_lem, _cl))
        LETS_W.setdefault((_lem['inf'], tuple(_cl)), _w)
assert not set(LETS_SURF) & (set(FORMS) | set(IMPER))


# ---------- nouns, adjectives and other tables built from lex_es ----------
def _plural(word):
    first, sep, rest = word.partition(' ')
    if first[-1] in 'aeiouáéó':
        first += 's'
    elif first[-1] == 'z':
        first = first[:-1] + 'ces'
    elif first[-2] in 'áéíóú' and first[-1] in 'ns':
        first = first[:-2] + _plain(first[-2]) + first[-1] + 'es'       # estación -> estaciones
    else:
        first += 'es'
    return first + sep + rest


def _alias(index):
    """Also accept surfaces typed without accents, where that is not another word."""
    for toks, val in list(index.items()):
        bare = tuple(_plain(w) for w in toks)
        if bare != toks and bare not in index and not (len(bare) == 1 and bare[0] in FORMS):
            index[bare] = val


NOUN_G, NOUN_SG, NOUN_PL, ANIMATE = {}, {}, {}, set()
NOUN_SURF = {}                       # tuple of tokens -> (key, is_plural)
for _k, _s in L.NOUN.items():
    _g, _, _forms = _s.partition(' ')
    NOUN_G[_k] = _g[0]
    if _g.endswith('*'):
        ANIMATE.add(_k)
    for _n, _w in enumerate(_forms.split('/')):
        _sg, _, _pl = _w.partition('|')
        _pl = _pl or _plural(_sg)
        if not _n:
            NOUN_SG[_k], NOUN_PL[_k] = _sg, _pl
        for _surface, _is_pl in ((_sg, False), (_pl, True))[:1 if _pl == '-' else 2]:
            assert NOUN_SURF.setdefault(_toks(_surface), (_k, _is_pl)) == (_k, _is_pl), _surface
_alias(NOUN_SURF)
POSSESSED = {k: s.split('|') for k, s in L.POSSESSED.items()}
NOUN_MAXLEN = max(map(len, NOUN_SURF))


def _inflect(word):
    """[masculine singular, feminine singular, masculine plural, feminine plural]"""
    if word.endswith('='):
        return [word[:-1]] * 4
    sg = [word, word[:-1] + 'a' if word.endswith('o') else word]
    return sg + [w + 's' if w[-1] in 'aeiou' else w[:-1] + 'ces' if w[-1] == 'z' else w + 'es' for w in sg]


ADJ_COP = {k: v[0] for k, v in L.ADJ.items()}
ADJ_PRED = {k: _inflect(v[1].split('/')[0]) for k, v in L.ADJ.items()}
ADJ_ATTR = {k: _inflect(v[2].split('/')[0]) for k, v in L.ADJ.items()}
ADJ_PRED_A = {k: _inflect(v[1]) for k, v in L.ADJ_ANIMATE.items()}      # for people and animals
ADJ_ATTR_A = {k: _inflect(v[2]) for k, v in L.ADJ_ANIMATE.items()}
ATTR_SURF, ATTR_SURF_A = {}, {}      # tuple of tokens -> key, after a noun / after a person or animal
# after that copula: tuple of tokens -> (key, subject must be animate: True, False or None for either)
PRED_SURF = {'estar': {}, 'ser': {}, 'llegar': {}, 'tener': {}}
for _k, (_cop, _pred, _attr) in L.ADJ.items():
    for _w in _attr.split('/'):
        for _f in _inflect(_w):
            for _index in (ATTR_SURF,) if _k in L.ADJ_ANIMATE else (ATTR_SURF, ATTR_SURF_A):
                assert _index.setdefault(_toks(_f), _k) == _k, _f
    for _w in _pred.split('/'):
        for _f in _inflect(_w):
            _v = (_k, False if _k in L.ADJ_ANIMATE else None)
            assert PRED_SURF[_cop].setdefault(_toks(_f), _v) == _v, _f
for _k, (_cop, _pred, _attr) in L.ADJ_ANIMATE.items():
    for _f in _inflect(_attr):
        assert ATTR_SURF_A.setdefault(_toks(_f), _k) == _k, _f
    for _f in _inflect(_pred):
        assert PRED_SURF[_cop].setdefault(_toks(_f), (_k, True)) == (_k, True), _f
for _k, (_cop, _pred, _attr) in L.ADJ.items():      # "está preparado" as well as "está listo"
    for _w in _attr.split('/'):
        for _f in _inflect(_w):
            PRED_SURF[_cop].setdefault(_toks(_f), (_k, False if _k in L.ADJ_ANIMATE else None))
assert not (set(ATTR_SURF) | set(ATTR_SURF_A)) & set(NOUN_SURF)
for _index in (ATTR_SURF, ATTR_SURF_A, *PRED_SURF.values()):
    _alias(_index)


def _surf(table):
    canon = {k: s.split('/')[0] for k, s in table.items()}
    index = {}
    for k, s in table.items():
        for w in s.split('/'):
            assert index.setdefault(_toks(w.replace(',', '')), k) == k, w
    _alias(index)
    return canon, index


ADV_W, ADV_SURF = _surf(L.ADV)
ADV_SURF.pop(('solo',), None)                       # the adjective ALONE
OWN_DET = {'1S': 'my', '2S': 'your', '1P': 'our'}   # me rompí la pierna = I broke my leg
TIME_W, TIME_SURF = _surf(L.TIME)
INTJ_W, INTJ_SURF = _surf(L.INTJ)
CONN_W, CONN_SURF = _surf(L.CONN)
FRAME_W, FRAME_SURF = _surf(L.FRAME)
for _t in [t for t in INTJ_SURF if t[0] == 'si']:   # "si" is IF, never an unaccented "sí"
    del INTJ_SURF[_t]
ADV_MAXLEN, TIME_MAXLEN = max(map(len, ADV_SURF)), max(map(len, TIME_SURF))
UNIT_W = {k: s.split('/')[0] for k, s in L.UNIT.items()}
UNIT_SURF = {}
for _k, _s in L.UNIT.items():
    for _w in _s.split('/'):
        for _f in (_w, _w + 's', _plain(_w), _plain(_w) + 's'):
            UNIT_SURF[_f] = _k
CONJ = {w: k for k, s in L.CONN.items() for w in s.split('/')}

SUBJ_W = {'1S': 'yo', '2S': 'tú', '3SM': 'él', '3SF': 'ella', 'IT': 'eso', '1P': 'nosotros', '2P': 'vosotros',
          '3P': 'ellos'}
SUBJ_SURF = {'yo': '1S', 'tú': '2S', 'él': '3SM', 'ella': '3SF', 'eso': 'IT', 'esto': 'IT', 'nosotros': '1P',
             'nosotras': '1P', 'vosotros': '2P', 'vosotras': '2P', 'ellos': '3P', 'ellas': '3P'}
KEPT = ('3SM', '3SF', 'IT', '3P')                   # subject pronouns that are always written
PERSON = {'1S': 0, '2S': 1, '3SM': 2, '3SF': 2, 'IT': 2, '1P': 3, '2P': 4, '3P': 5}
NULL = {0: '1S', 1: '2S', 3: '1P', 4: '2P'}         # persons a verb ending identifies on its own
PRON_W = {'1S': 'mí', '2S': 'ti', 'IT': 'eso', '1P': 'nosotros', '2P': 'vosotros', '3P': 'ellos'}
PRON_SURF = {'mí': '1S', 'ti': '2S', 'eso': 'IT', 'esto': 'IT', 'nosotros': '1P', 'nosotras': '1P',
             'vosotros': '2P', 'vosotras': '2P', 'ellos': '3P', 'ellas': '3P'}
WITH_ME = {'conmigo': '1S', 'contigo': '2S'}
# after "a", the one who likes: a mí me gusta, a ella le gusta
EXP_SURF = {'mí': '1S', 'ti': '2S', 'él': '3SM', 'ella': '3SF', 'eso': 'IT', 'esto': 'IT', 'nosotros': '1P',
            'nosotras': '1P', 'vosotros': '2P', 'vosotras': '2P', 'ellos': '3P', 'ellas': '3P'}
#           masculine sg, feminine sg, masculine pl, feminine pl
DET_W = {'def': 'el la los las', 'indef': 'un una unos unas', 'bare': '   ', 'my': 'mi mi mis mis',
         'your': 'tu tu tus tus', 'our': 'nuestro nuestra nuestros nuestras', 'this': 'este esta estos estas'}
DET_W = {k: s.split(' ') for k, s in DET_W.items()}
DET_SURF = {w: (d, i >= 2) for d, forms in DET_W.items() for i, w in enumerate(forms) if w}
DET_SURF.update({'algún': ('some', False), 'alguna': ('some', False), 'algunos': ('some', True),
                 'algunas': ('some', True)})
PREP_W = {'IN': 'dentro de', 'NEAR': 'cerca de', 'FROM': 'desde', 'WITH': 'con'}
PREPS = [(('dentro', 'de'), 'IN'), (('cerca', 'de'), 'NEAR'), (('desde',), 'FROM'), (('con',), 'WITH'),
         (('en',), 'LOC'), (('a',), 'LOC'), (('hasta',), 'LOC')]
DEICTIC_W = {'HERE': 'aquí', 'THERE': 'allí'}
DEICTIC = {'aquí': 'HERE', 'aqui': 'HERE', 'acá': 'HERE', 'allí': 'THERE', 'alli': 'THERE', 'allá': 'THERE',
           'ahí': 'THERE'}
WH_SURF = {('dónde',): 'WHERE', ('donde',): 'WHERE', ('adónde',): 'WHERE', ('adonde',): 'WHERE',
           ('a', 'dónde'): 'WHERE', ('a', 'donde'): 'WHERE', ('cuándo',): 'WHEN', ('cuando',): 'WHEN',
           ('qué',): 'WHAT', ('que',): 'WHAT'}
# de la ... after a clock time -> the hours it can follow, and the period it gives
DAYPART = {('de', 'la', 'mañana'): {h: 'AM' for h in range(1, 12)},
           ('de', 'la', 'madrugada'): {h: 'AM' for h in (12, 1, 2, 3, 4, 5, 6)},
           ('de', 'la', 'tarde'): {h: 'PM' for h in (12, 1, 2, 3, 4, 5, 6, 7, 8)},
           ('de', 'la', 'noche'): {12: 'AM', 1: 'AM', 2: 'AM', 3: 'AM', 4: 'AM', 6: 'PM', 7: 'PM', 8: 'PM',
                                   9: 'PM', 10: 'PM', 11: 'PM'},
           ('de', 'el', 'mediodía'): {12: 'PM'}, ('am',): {h: 'AM' for h in range(1, 13)},
           ('pm',): {h: 'PM' for h in range(1, 13)}}
DAYPART[('de', 'la', 'manana')] = DAYPART[('de', 'la', 'mañana')]

KNOWN = set()
for _index in (NOUN_SURF, ATTR_SURF, ATTR_SURF_A, ADV_SURF, TIME_SURF, INTJ_SURF, CONN_SURF, FRAME_SURF, WH_SURF,
               DAYPART, *PRED_SURF.values()):
    for _t in _index:
        KNOWN.update(_t)
KNOWN.update(FORMS, SJ_FORMS, LETS_SURF, SHOULD_SJ_SURF, IMPER, INF_CL, SHOULD_SURF, UNIT_SURF, SUBJ_SURF, PRON_SURF, WITH_ME, CLITICS, DET_SURF,
             DEICTIC, L.NUMWORD, L.CONTRACT, (w for p, _ in PREPS for w in p),
             'no que de por favor durante junto la las el'.split())
assert not [n for n in SAFE_NAMES if n.lower() in KNOWN]


def _agr(subj):
    """Person index of the verb form a subject takes."""
    if isinstance(subj, str):
        return PERSON[subj]
    return 5 if isinstance(subj, NP) and subj.num >= 1 else 2


def _personal(v):
    """Would this value take the personal "a" as an object?"""
    if isinstance(v, NP):
        return v.head in ANIMATE and v.det != 'bare' and not (v.det == 'indef' and v.head in L.ANIMAL)
    return v[0] == 'name'


def _marked(lem, v):
    """Does this verb mark this object with "a"? Necesito un médico, but veo a un médico."""
    if lem['iobj']:
        return True
    return _personal(v) and not (lem['key'] in L.NO_A and isinstance(v, NP) and v.det == 'indef')


def _past_time(time):
    """Does the time expression put the clause in the past (ayer, anoche)?"""
    return bool(time) and time[0] == 't' and time[1] in L.TIME_PAST


def _animate(v):
    """A person or an animal? Decides tener calor / estar caliente and bajo / corto."""
    if isinstance(v, str):
        return v != 'IT'
    return v.head in ANIMATE if isinstance(v, NP) else True


def _a_is_object(lem):
    """After this verb with no object yet, is "a" + person an object rather than a destination?"""
    return lem['ocon'] != '-o' and not lem['oprep'] and not any(lem is m for m in BARE_OBJ)


def _locprep(lem):
    return 'a' if lem['key'] in MOTION else 'en'


# ---------- rendering ----------
def _home(np):
    return np == NP('HOME', 'def')


def r_np(np, prep=False):
    """prep: directly after a preposition, where the plain definite HOME is "casa" (en casa)."""
    if _home(np):
        return 'casa' if prep else 'el hogar'
    if (np.head, np.det, np.num) == ('NIGHT', 'this', 0):       # "esta noche" is the time "tonight"
        return 'la noche de hoy' + (' ' + ADJ_ATTR[np.adj][1] if np.adj else '')
    plural = np.num >= 1
    form = (NOUN_G[np.head] == 'f') + 2 * plural
    det = DET_W[np.det][form]
    if np.head in L.EL_FEM and not plural and np.det in ('def', 'indef'):
        det = DET_W[np.det][0]                      # el agua, un agua
    if np == NP('HOUSE', 'bare') and prep:
        det = 'alguna'                              # "en casa" is "at home"
    noun = NOUN_PL[np.head] if plural else NOUN_SG[np.head]
    if np.head in POSSESSED and np.det in ('my', 'your', 'our'):
        noun = POSSESSED[np.head][plural]           # mi hijo
    adj = (ADJ_ATTR_A if np.adj in ADJ_ATTR_A and np.head in ANIMATE else ADJ_ATTR)[np.adj][form] if np.adj else ''
    return ' '.join(w for w in (det, str(np.num) if np.num >= 2 else '', noun, adj) if w)


def r_prep(prep, v):
    """Preposition + value, with conmigo / contigo and al / del."""
    if isinstance(v, NP):
        text = r_np(v, prep=True)
        if text.startswith('el ') and (prep == 'a' or prep.endswith(' de')):
            return prep + 'l ' + text[3:]
        return prep + ' ' + text
    if v[0] == 'name':
        return prep + ' ' + v[1]
    if prep.endswith('con') and v[1] in ('1S', '2S'):
        return prep + ('migo' if v[1] == '1S' else 'tigo')
    return prep + ' ' + PRON_W[v[1]]


def r_time(t):
    if t[0] == 't':
        return TIME_W[t[1]]
    if t[0] in ('in', 'for'):
        return f"{'en' if t[0] == 'in' else 'durante'} {t[1]} {UNIT_W[t[2]]}{'s' if t[1] != 1 else ''}"
    _, h, m, period = t
    part = {'N': '', 'AM': ' de la noche' if h == 12 else ' de la mañana',
            'PM': ' del mediodía' if h == 12 else ' de la tarde' if h <= 8 else ' de la noche'}[period]
    return ('a la ' if h == 1 else 'a las ') + str(h) + (f':{m:02d}' if m else '') + part


def render(item):
    if not isinstance(item, Clause):
        validate(item)
        if item[0] != 'intj':
            return item[-1]
        body = cap(INTJ_W[item[1]]) + (', ' + item[2] if len(item) > 2 else '')
        return ('¿' + body + '?' if item[1] in L.INTJ_QUESTION else
                '¡' + body + '!' if item[1] in L.INTJ_EXCLAIM else body + '.')
    c = validate(item)
    kind, key = c.pred
    if kind == 'a':
        animate = key in L.ADJ_ANIMATE and _animate(c.subj)
        lems = [COPULA[L.ADJ_ANIMATE[key][0] if animate else ADJ_COP[key]]]
    else:
        thing = c.obj == ('pro', 'IT') or (isinstance(c.obj, NP) and c.obj.head not in ANIMATE)
        lems = [m for m in V[key] if m['ocon'] != ('-o' if c.obj is not None else '+o') and (thing or not m['thing'])]
    # "Ya voy." and "¿Qué pasó Ana?" are stock phrases: say the clause another way
    for lem, periph in [(m, p) for m in lems for p in (False, True)]:
        text = _clause(c, lem, periph)
        low, orig, _ = _tokens(text.rstrip('.?!'))
        stock = _stock(low, orig)
        if not stock or (stock[0] in L.INTJ_QUESTION) != text.endswith('?'):
            break
    return text


def _clause(c, lem, periph):
    """The sentence with this verb. periph: with estar / haber instead of the plain present / past."""
    kind, key = c.pred
    animate = kind == 'a' and key in L.ADJ_ANIMATE and _animate(c.subj)
    hope = c.frame == 'HOPE'                        # espero que + subjunctive
    wh = c.act in ('WHERE', 'WHEN', 'WHAT')
    si = pi = _agr(c.subj)                          # si: the subject; pi: what the verb agrees with
    if lem['dat']:                                  # gustar agrees with the thing liked
        pi = 2 if c.obj is None else _agr(c.obj[1] if c.obj[0] == 'pro' else c.obj)
    imperfect = c.tense == 'PAST' and lem['stative'] and not hope
    shared13 = imperfect or c.modal == 'SHOULD' or hope     # estaba, debería, venga: yo or él

    clitics, obj, subj = ([REFL[pi]] if lem['refl'] else []), '', ''
    if lem['dat']:
        clitics = [DAT_CL[si]]
        if isinstance(c.obj, NP):
            obj = r_np(c.obj)
        elif c.obj is not None and c.obj[0] == 'name':
            obj = c.obj[1]
        elif c.obj is not None and (c.obj[1] in KEPT or (c.obj[1] == '1S' and shared13)):
            obj = SUBJ_W[c.obj[1]]                  # me gusta eso, me gustan ellos
        if isinstance(c.subj, NP):
            subj = r_prep('a', c.subj)
        elif not isinstance(c.subj, str):
            subj = 'a ' + c.subj[1]
        elif c.subj in KEPT:
            subj = 'a ' + SUBJ_W[c.subj]            # "le gusta" alone does not say who
    else:
        if c.obj is not None:
            if (lem['own'] and c.act != 'LETS' and isinstance(c.obj, NP) and c.obj.head in L.BODY
                    and isinstance(c.subj, str) and OWN_DET.get(c.subj) == c.obj.det):
                clitics.append(REFL[pi])            # me rompí la pierna
                obj = r_np(NP(c.obj.head, 'def', c.obj.num, c.obj.adj))
            elif lem['oprep']:
                obj = r_prep(lem['oprep'], c.obj)
            elif not isinstance(c.obj, NP) and c.obj[0] == 'pro':
                clitics.append((IOBJ_CL if lem['iobj'] else OBJ_CL)[c.obj[1]])
            elif _marked(lem, c.obj) and not any(lem is m for m in BARE_OBJ):
                obj = r_prep('a', c.obj)
            else:
                obj = r_np(c.obj) if isinstance(c.obj, NP) else c.obj[1]
        if isinstance(c.subj, NP):
            subj = r_np(c.subj)
        elif not isinstance(c.subj, str):
            subj = c.subj[1]
        elif c.subj in KEPT or (c.subj == '1S' and shared13):
            subj = SUBJ_W[c.subj]

    no = ['no'] if c.neg else []
    shared = pi == 3 and lem['amb'] and not hope    # llegamos: present and preterite
    # "Cocina cocina." would also be "cook kitchen"
    echo = lambda form: periph or (c.act in ('S', 'Q') and subj == form)    # noqa: E731
    shout = False
    if c.act == 'R':
        group = no + clitics + [lem['subj']] if c.neg else [IMPER_W[lem['inf'], tuple(clitics)]]
        shout = group[0] in COLLIDE and not c.polite        # ¡Trae agua! is not "it brings water"
    elif c.act == 'LETS':
        group = no + clitics + [lem['sj'][3]] if c.neg else [LETS_W[lem['inf'], tuple(clitics)]]
    elif c.modal:
        mood = 'sj' if hope else 'pres'
        modal = {'CAN': PODER[mood], 'WANT': QUERER[mood], 'MUST': TENER[mood],
                 'SHOULD': SHOULD_SJ_W if hope else SHOULD_W}[c.modal]
        group = no + clitics + [modal[pi]] + (['que'] if c.modal == 'MUST' else []) + [lem['inf']]
    elif hope:
        if c.tense == 'FUT':
            group = no + clitics + [IR['sj'][pi], 'a', lem['inf']]
        elif c.tense == 'PAST':
            group = no + clitics + [HABER['sj'][pi], lem['part']]
        else:
            plain = not echo(lem['sj'][pi])
            group = no + clitics + ([lem['sj'][pi]] if plain else [ESTAR['sj'][pi], lem['ger']])
    elif c.tense == 'FUT' and c.conn == 'IF' and not c.frame:
        group = no + clitics + [IR['pres'][pi], 'a', lem['inf']]     # si va a venir, never "si vendrá"
    elif c.tense == 'FUT':
        group = no + clitics + [lem['fut'][pi]]
    elif imperfect:
        group = no + clitics + [lem['impf'][pi]]
    elif c.tense == 'PAST':
        plain = (not shared or _past_time(c.time)) and not echo(lem['pret'][pi])
        group = no + clitics + ([lem['pret'][pi]] if plain else [HABER['pres'][pi], lem['part']])
    else:
        plain = not (shared and _past_time(c.time)) and not echo(lem['pres'][pi])
        group = no + clitics + ([lem['pres'][pi]] if plain else [ESTAR['pres'][pi], lem['ger']])

    group += lem['post']                            # mandar un mensaje
    if kind == 'a':
        if isinstance(c.subj, NP):
            form = (NOUN_G[c.subj.head] == 'f') + 2 * (c.subj.num >= 1)
        else:
            form = (c.subj == '3SF') + 2 * (pi >= 3)
        group.append((ADJ_PRED_A if animate else ADJ_PRED)[key][form])

    loc = 'en' if kind == 'a' else _locprep(lem)
    # right after the verb, "a Ana" would be read as its object
    hasta = c.obj is None and _a_is_object(lem)
    tail = [obj]
    for n, (rel, val) in enumerate(c.pps):
        if val in ('HERE', 'THERE'):
            tail.append(DEICTIC_W[val])
        elif rel == 'LOC' and lem['oprep'] == 'en' and c.obj is None and n == 0:
            tail.append(r_prep('por', val))         # right after "montar", "en" is what is ridden
        elif rel == 'LOC':
            tail.append(r_prep('hasta' if loc == 'a' and hasta and _personal(val) else loc, val))
        elif rel == 'WITH' and lem['oprep'] == 'con' and c.obj is None and n == 0:
            tail.append(r_prep('junto con', val))   # right after "quedar", plain "con" is its object
        else:
            tail.append(r_prep(PREP_W[rel], val))
    if c.time:
        tail.append(r_time(c.time))

    front = [ADV_W[a] for a in c.advs if a in L.ADV_FRONT and c.act in ('S', 'Q')]
    back = [ADV_W[a] for a in c.advs if ADV_W[a] not in front]
    words = ([CONN_W[c.conn]] if c.conn else []) + ([FRAME_W[c.frame]] if c.frame else [])
    if wh:
        words += [('adónde' if kind == 'v' and key in MOTION else 'dónde') if c.act == 'WHERE'
                  else 'cuándo' if c.act == 'WHEN' else 'qué'] + group + [subj] + tail + back
    else:
        words += [subj] + front + group + tail + back
    body = cap(' '.join(w for w in words if w)) + (', por favor' if c.polite else '')
    return '¿' + body + '?' if wh or c.act == 'Q' else '¡' + body + '!' if shout else body + '.'


# ---------- parsing ----------
class _P:
    def __init__(self, low, orig, time=None, sj=False):
        self.t, self.o, self.n, self.pre, self.sj = low, orig, len(low), time, sj   # sj: after "espero que"

    def num(self, j, one_ok=False):
        if j >= self.n:
            return None
        w = self.t[j]
        v = int(w) if w.isdigit() and len(w) <= 5 else L.NUMWORD.get(w)
        if v is None and one_ok and w in ('un', 'una'):
            v = 1
        return v

    def np(self, i, adj_ok=True, prep=False):
        """[determiner] [count] noun [adjective]. prep: directly after a preposition."""
        t, n, j = self.t, self.n, i
        det = det_plural = None
        if j < n and t[j] in DET_SURF:
            det, det_plural = DET_SURF[t[j]]
            j += 1
        qty = self.num(j)
        if qty is not None:
            j += 1
        for length in range(min(NOUN_MAXLEN, n - j), 0, -1):
            hit = NOUN_SURF.get(tuple(t[j:j + length]))
            if hit:
                break
        else:
            return None
        head, plural = hit
        k, adj = j + length, None
        if head == 'NIGHT' and not plural and qty is None:
            if det == 'this':
                return None                         # "esta noche" is the time
            if det == 'def' and t[k:k + 2] == ['de', 'hoy']:
                det, k = 'this', k + 2              # la noche de hoy
        if adj_ok:
            index = ATTR_SURF_A if head in ANIMATE else ATTR_SURF
            for length in (2, 1):
                if k + length <= n and tuple(t[k:k + length]) in index:
                    adj, k = index[tuple(t[k:k + length])], k + length
                    break
        if det is not None and det_plural != plural:
            return None
        num = 1 if plural else 0
        if qty is not None:
            if det in ('indef', 'some'):
                return None
            if qty >= 2 and plural:
                num = qty
            elif qty == 1 and not plural and det is None:
                det = 'indef'
            else:
                return None
        if det == 'some':
            det = 'indef' if plural else 'bare'
        elif det is None:
            det = 'bare'
            if (head, num, adj) == ('HOUSE', 0, None) and qty is None and prep:
                head, det = 'HOME', 'def'           # en casa, a casa
        return NP(head, det, num, adj), k

    def name(self, i):
        o = self.o[i] if i < self.n else None
        if o and o[0].isupper() and self.t[i] not in KNOWN and NAME_RE.fullmatch(o):
            return ('name', o), i + 1
        return None

    def value(self, i, pro, prep=True):
        if i >= self.n:
            return None
        if pro and self.t[i] in PRON_SURF:
            return ('pro', PRON_SURF[self.t[i]]), i + 1
        return self.name(i) or self.np(i, prep=prep)

    def experiencer(self, i):
        """a + the one who likes: a Ana, a mí, al perro."""
        if i + 1 >= self.n or self.t[i] != 'a':
            return None
        if self.t[i + 1] in EXP_SURF:
            return EXP_SURF[self.t[i + 1]], i + 2
        return self.name(i + 1) or self.np(i + 1, prep=True)

    def subject(self, i, adj_ok=True):
        if i >= self.n:
            return None
        if self.t[i] in SUBJ_SURF:
            return SUBJ_SURF[self.t[i]], i + 1
        return self.name(i) or self.np(i, adj_ok)

    def time_at(self, j):
        t, n = self.t, self.n
        for length in range(min(TIME_MAXLEN, n - j), 0, -1):
            key = TIME_SURF.get(tuple(t[j:j + length]))
            if key:
                return ('t', key), j + length
        k = j + 2 if t[j:j + 2] == ['dentro', 'de'] else j + 1
        kind = 'in' if t[j] == 'en' or k == j + 2 else 'for' if t[j] in ('durante', 'por') else None
        if kind and k + 1 < n and t[k + 1] in UNIT_SURF:
            v = self.num(k, one_ok=True)
            if v is not None and v >= 1:
                return (kind, v, UNIT_SURF[t[k + 1]]), k + 2
        if t[j] == 'a' and j + 2 < n and t[j + 1] in ('la', 'las'):
            hm = clock(t[j + 2])
            if hm and not self.np(j + 1):           # "a las 7 casas" is a place, not a time
                for length in (3, 1):
                    hours = DAYPART.get(tuple(t[j + 3:j + 3 + length]))
                    if hours:
                        if hm[0] not in hours:
                            return None
                        return ('at', hm[0], hm[1], hours[hm[0]]), j + 3 + length
                hp = to12(hm[0])
                return ('at', hp[0], hm[1], hp[1]), j + 3
        return None

    def tail(self, j, loc, a_person=True, por=False):
        """Everything after the object: prepositional phrases and one time, in any order.
        a_person: may "a" + person be a destination here? por: is "por" a place (montar por el parque)?"""
        t, n, pps, time = self.t, self.n, {}, None
        while j < n:
            r = self.time_at(j)
            if r:
                if time:
                    return None
                time, j = r
                continue
            if t[j] == 'junto' and j + 1 < n and (t[j + 1] == 'con' or t[j + 1] in WITH_ME):
                j += 1
            if t[j] in DEICTIC:
                rel, val, j = 'LOC', DEICTIC[t[j]], j + 1
            elif t[j] in WITH_ME:
                rel, val, j = 'WITH', ('pro', WITH_ME[t[j]]), j + 1
            else:
                for prep, rel in PREPS + [(('por',), 'LOC')] * por:
                    if tuple(t[j:j + len(prep)]) == prep:
                        break
                else:
                    return None
                v = self.value(j + len(prep), pro=True)
                if not v:
                    return None
                val, j = v
                if rel == 'LOC' and prep[0] != 'por' and (loc != 'en' if prep[0] == 'en' else loc != 'a'):
                    return None
                if prep[0] == 'a' and _personal(val) and not a_person:
                    return None                     # "llevo a Ana": an object; the destination is "hasta Ana"
                if prep[0] == 'con' and val in (('pro', '1S'), ('pro', '2S')):
                    return None                     # conmigo, contigo
            if rel in pps:
                return None
            pps[rel] = val
        return tuple(sorted(pps.items(), key=lambda p: RELS.index(p[0]))), time

    def rest(self, k, lem, clitic):
        """Object and tail after the verb group (and subject). Yields (obj, pps, time, marked);
        marked: the object cannot be taken for a subject (a clitic, or after "a" / "con")."""
        t, n, loc = self.t, self.n, _locprep(lem)
        if clitic is not None:
            tl = self.tail(k, loc) if _takes_clitic(lem) else None
            if tl:
                yield (('pro', clitic),) + tl + (True,)
            return
        con = lem['oprep'] == 'con'
        marked = lem['oprep'] and k < n and (t[k] == lem['oprep'] or (con and t[k] in WITH_ME))
        marked = marked and not self.time_at(k)     # monto en 1 hora
        if lem['ocon'] != '+o' and not marked:
            tl = self.tail(k, loc, not _a_is_object(lem), lem['oprep'] == 'en')
            if tl:
                yield (None,) + tl + (True,)
        if lem['ocon'] == '-o' or k >= n:
            return
        if lem['oprep']:
            if con and t[k] in WITH_ME:
                v = ('pro', WITH_ME[t[k]]), k + 1
            else:
                v = self.value(k + 1, pro=True) if marked else None
                if con and v and v[0] in (('pro', '1S'), ('pro', '2S')):
                    v = None
        elif t[k] == 'a':
            v = self.value(k + 1, pro=False) if _a_is_object(lem) else None
            if v and not _marked(lem, v[0]):
                v = None
        elif lem['iobj']:
            v = None
        else:
            v = self.value(k, pro=False, prep=False)    # the personal "a" may be missing
        if v:
            tl = self.tail(v[1], loc)
            if tl:
                yield (v[0],) + tl + (bool(lem['oprep']) or t[k] == 'a',)

    def infinitive(self, j, tense, modal, pi, neg, cl, nonull=False):
        if j >= self.n:
            return
        for lem, tag, _ in FORMS.get(self.t[j], ()):
            if tag == 'inf':
                yield lem, tense, modal, pi, neg, cl, j + 1, False, nonull
        if not cl:
            for lem, c in INF_CL.get(self.t[j], ()):
                yield lem, tense, modal, pi, neg, [c], j + 1, False, nonull

    def groups(self, j):
        """Verb groups starting at j: [no] [clitics] verb, with auxiliaries and modals.
        Yields (lemma, tense, modal, person, neg, clitics, next, ambiguous, nonull)."""
        t, n = self.t, self.n
        neg = j < n and t[j] == 'no'
        j += neg
        cl = []
        while j < n and t[j] in CLITICS and len(cl) < 2:
            cl.append(t[j])
            j += 1
        if j >= n:
            return
        nxt = t[j + 1] if j + 1 < n else None
        if self.sj:
            # every subjunctive form is yo or él: without a subject it does not say who
            should = SHOULD_SJ_SURF
            heads = [(lem, 'pres', pi, pi in (0, 2)) for lem, pi in SJ_FORMS.get(t[j], ())]
        else:
            # estaba is yo or él too
            should = SHOULD_SURF
            heads = [(lem, tag, pi, tag == 'impf' and pi in (0, 2)) for lem, tag, pi in FORMS.get(t[j], ())
                     if tag in TENSE_OF]
        for pi in should.get(t[j], ()):
            yield from self.infinitive(j + 1, 'PRES', 'SHOULD', pi, neg, cl, nonull=pi in (0, 2))
        for lem, tag, pi, nonull in heads:
            yield (lem, TENSE_OF[tag], None, pi, neg, cl, j + 1,
                   not self.sj and pi == 3 and tag in ('pres', 'pret') and lem['amb'], nonull)
            if tag != 'pres':
                continue
            if lem is HABER or lem is ESTAR:
                want, tense = ('part', 'PAST') if lem is HABER else ('ger', 'PRES')
                for lem2, tag2, _ in FORMS.get(nxt, ()):
                    if tag2 == want:
                        yield lem2, tense, None, pi, neg, cl, j + 2, False, nonull
            if lem is PODER:
                yield from self.infinitive(j + 1, 'PRES', 'CAN', pi, neg, cl, nonull)
            if lem is QUERER:
                yield from self.infinitive(j + 1, 'PRES', 'WANT', pi, neg, cl, nonull)
            if lem is TENER and nxt == 'que':
                yield from self.infinitive(j + 2, 'PRES', 'MUST', pi, neg, cl, nonull)
            if lem is IR and nxt == 'a':
                yield from self.infinitive(j + 2, 'FUT', None, pi, neg, cl, nonull)

    def imperatives(self):
        t, n = self.t, self.n
        if t[0] != 'no':
            for lem, cl in IMPER.get(t[0], ()):
                yield lem, 'PRES', None, 1, False, cl, 1, False, False
            return
        j, cl = 1, []
        while j < n and t[j] in CLITICS and len(cl) < 2:
            cl.append(t[j])
            j += 1
        for lem, tag, _ in FORMS.get(t[j], ()) if j < n else ():
            if tag == 'subj':
                yield lem, 'PRES', None, 1, True, cl, j + 1, False, False

    def lets(self):
        t, n = self.t, self.n
        if t[0] != 'no':
            for lem, cl in LETS_SURF.get(t[0], ()):
                yield lem, 'PRES', None, 3, False, cl, 1, False, False
            return
        j, cl = 1, []
        while j < n and t[j] in CLITICS and len(cl) < 2:
            cl.append(t[j])
            j += 1
        for lem, pi in SJ_FORMS.get(t[j], ()) if j < n else ():
            if pi == 3:
                yield lem, 'PRES', None, 3, True, cl, j + 1, False, False

    def liked(self, group, subj, act, exp):
        """gustar: [a Ana] le gusta [el café]. Yields (pred, who likes, what, pps, time)."""
        lem, tense, modal, pi, neg, cl, j, ambiguous, nonull = group
        t, n = self.t, self.n
        if len(cl) != 1 or cl[0] not in DAT_SURF or (subj is not None and not exp):
            return
        di, who = DAT_SURF[cl[0]], []
        if subj is not None:
            who.append((subj, j))
        else:
            if di in NULL:                          # "le gusta" alone is he, she or it
                who.append((NULL[di], j))
            e = self.experiencer(j) if act in ('WHERE', 'WHEN', 'WHAT') else None
            if e:                                   # ¿Qué le gusta a Ana?
                who.append(e)
        for s, k in who:
            if _agr(s) != di:
                continue
            what = []
            if pi in NULL and not nonull:
                what.append((('pro', NULL[pi]), k))                 # le gustas
            if pi == 0 and nonull and t[k:k + 1] == ['yo']:
                what.append((('pro', '1S'), k + 1))
            if pi == 2:
                what.append((None, k))
                if t[k:k + 1] in (['eso'], ['esto']):
                    what.append((('pro', 'IT'), k + 1))
                v = self.name(k) or self.np(k)
                if v and (not isinstance(v[0], NP) or v[0].num == 0):
                    what.append(v)
            if pi == 5:
                if t[k:k + 1] in (['ellos'], ['ellas']):
                    what.append((('pro', '3P'), k + 1))
                v = self.np(k)
                if v and v[0].num >= 1:
                    what.append(v)
            for obj, k2 in what:
                tl = self.tail(k2, 'en')
                if tl:
                    yield (('v', lem['key']), s, obj) + tl

    def finish(self, group, subj, act, exp=False):
        """Readings for one verb group. subj is the subject already read before it, or None.
        exp: it was read as "a ..." (a Ana le gusta)."""
        lem, tense, modal, pi, neg, cl, j, ambiguous, nonull = group
        if lem['dat']:
            yield from self.emit(self.liked(group, subj, act, exp), group, act)
            return
        if exp:
            return
        cl = list(cl)
        if lem is SABER and cl == ['lo']:           # lo sé
            lem = CONOCER
        if lem['post']:
            if self.t[j:j + len(lem['post'])] != lem['post']:
                return
            j += len(lem['post'])
        if lem['refl']:
            if not cl or cl[0] != REFL[pi]:
                return
            del cl[0]
        if len(cl) > 1 or (cl and cl[0] not in _clmap(lem)):
            return
        clitic = _clmap(lem)[cl[0]] if cl else None

        wh = act in ('WHERE', 'WHEN', 'WHAT')

        def subjects(k, adj_ok=True, verbal=False):
            if subj is not None:
                if _agr(subj) == pi and adj_ok:
                    yield subj, k
                return
            # no subject: only yo, tú, nosotros, vosotros. "Compró el pan" is he, she or it.
            if pi in NULL and not nonull and adj_ok:
                yield NULL[pi], k
            if wh or act == 'Q':                    # ¿Dónde está José? ¿Viene Ana?
                s = self.subject(k, adj_ok)
                # "¿Tiene la llave?": a thing after the verb is the object of an unnamed he or she
                if s and s[0] == lem['notobj']:
                    return                          # ¿Cuándo manda un mensaje Ana?
                if s and _agr(s[0]) == pi and (wh or not verbal or isinstance(s[0], str) or _personal(s[0])):
                    yield s

        found = []
        if lem['own'] and cl and cl[0] == REFL[pi] and NULL.get(pi) in OWN_DET:
            for s, k in subjects(j, verbal=True):   # me rompí la pierna
                for obj, pps, time, _ in self.rest(k, lem, None) if s == NULL[pi] else ():
                    if isinstance(obj, NP) and obj.head in L.BODY and obj.det == 'def':
                        found.append((('v', lem['key']), s, NP(obj.head, OWN_DET[s], obj.num, obj.adj), pps, time))
        if lem['key'] and lem['key'] != 'BE_AT':
            for s, k in subjects(j, verbal=True):
                for obj, pps, time, _ in self.rest(k, lem, clitic):
                    if obj is None or obj != lem['notobj']:
                        found.append((('v', lem['key']), s, obj, pps, time))
        if clitic is None and lem is ESTAR:
            for s, k in subjects(j):
                tl = self.tail(k, 'en')
                if tl:
                    found.append((('v', 'BE_AT'), s, None) + tl)
        if clitic is None and lem['cop']:
            index = PRED_SURF[lem['cop']]

            for length in (2, 1):
                hit = index.get(tuple(self.t[j:j + length])) if j + length <= self.n else None
                if hit:
                    for s, k in subjects(j + length):
                        tl = self.tail(k, 'en')
                        if tl and hit[1] in (None, _animate(s)):
                            found.append((('a', hit[0]), s, None) + tl)
            # ¿Está el sendero abierto? Not in wh-questions with estar or llegar, where an adjective
            # after the subject belongs to it: ¿Dónde está el perro cansado?
            if lem['cop'] == 'ser' or (lem['cop'] == 'estar' and act == 'Q'):
                for s, k in subjects(j, adj_ok=False):
                    for length in (2, 1):
                        hit = index.get(tuple(self.t[k:k + length])) if k + length <= self.n else None
                        tl = self.tail(k + length, 'en') if hit and hit[1] in (None, _animate(s)) else None
                        if tl:
                            found.append((('a', hit[0]), s, None) + tl)
        yield from self.emit(found, group, act)

    def emit(self, found, group, act):
        _, tense, modal, _, neg, _, _, ambiguous, _ = group
        for pred, s, obj, pps, time in found:
            if self.pre:
                if time:
                    continue
                time = self.pre
            if ambiguous and _past_time(time) != (tense == 'PAST'):
                continue                            # llegamos: past with ayer / anoche, else present
            yield dict(act=act, pred=pred, tense=tense, neg=neg, modal=modal, subj=s, obj=obj, pps=pps,
                       time=time)

    def fronted(self, act):
        s, bare = self.subject(0), self.subject(0, adj_ok=False)
        # "la linterna limpia la llave": the word after the noun may be the verb, not an adjective
        for s in [s, bare] if s != bare else [s]:
            if s and self.t[:1] != self.t[1:2]:     # "cocina cocina": the first word is the verb
                for g in self.groups(s[1]):
                    yield from self.finish(g, s[0], act)
        e = self.experiencer(0)
        if e:
            for g in self.groups(e[1]):
                yield from self.finish(g, e[0], act, exp=True)

    def statement(self):
        yield from self.fronted('S')
        for g in self.groups(0):
            yield from self.finish(g, None, 'S')

    def question(self, act, start):
        if act == 'Q':
            yield from self.fronted('Q')
        for g in self.groups(start):
            yield from self.finish(g, None, act)

    def request(self):
        for g in self.imperatives():
            yield from self.finish(g, '2S', 'R')
        for g in self.lets():
            yield from self.finish(g, '1P', 'LETS')


def _cut(low, orig, index, maxlen):
    """Remove every phrase of index from the token lists. Returns the keys found."""
    found, i = [], 0
    while i < len(low):
        for length in range(min(maxlen, len(low) - i), 0, -1):
            key = index.get(tuple(low[i:i + length]))
            if key:
                found.append(key)
                del low[i:i + length], orig[i:i + length]
                break
        else:
            i += 1
    return found


def _tokens(body):
    low, orig, shout = [], [], False
    for tok in tokenize(body):
        if tok in (',', '¿', '¡'):
            shout = shout or tok == '¡'
            continue
        w = tok.lower().replace('’', "'")
        if w in L.CONTRACT:
            for x in L.CONTRACT[w].split():
                low.append(x); orig.append(None)
        else:
            low.append(w); orig.append(tok)
    return low, orig, shout


def _stock(low, orig):
    """(stock phrase, name it is said to or None), if that is what the tokens are."""
    key = INTJ_SURF.get(tuple(low))
    if key:
        return key, None
    key, name = INTJ_SURF.get(tuple(low[:-1])), _P(low, orig).name(len(low) - 1)
    if key and name:                                # Gracias Ana.
        try:
            return validate(('intj', key, name[0][1]))[1:]
        except ValueError:
            pass
    return None


def parse(body, term):
    low, orig, shout = _tokens(body)
    shout = shout or term == '!'
    if not low:
        return None
    stock = _stock(low, orig)
    if stock and (stock[0] in L.INTJ_QUESTION) == (term == '?'):
        return ('intj', stock[0]) + ((stock[1],) if stock[1] else ())

    conn = frame = None
    for length in (2, 1):
        if tuple(low[:length]) in CONN_SURF and len(low) > length:
            conn = CONN_SURF[tuple(low[:length])]
            low, orig = low[length:], orig[length:]
            break
    for length in (4, 3, 2):
        if tuple(low[:length]) in FRAME_SURF and len(low) > length and term != '?':
            frame = FRAME_SURF[tuple(low[:length])]
            low, orig = low[length:], orig[length:]
            break
    polite = bool(_cut(low, orig, {('por', 'favor'): True}, 2))
    advs = _cut(low, orig, ADV_SURF, ADV_MAXLEN)
    if len(set(advs)) != len(advs) or len(advs) > 2 or not low:
        return None
    advs = tuple(sorted(advs, key=RANK['adv'].get))

    act, start = 'Q', 0
    if term == '?':
        for length in (2, 1):
            if tuple(low[:length]) in WH_SURF:
                act, start = WH_SURF[tuple(low[:length])], length
                break
    p = _P(low, orig, sj=frame == 'HOPE')
    if not start:
        front = p.time_at(0)                        # "Mañana traeré la radio."
        if front and front[1] < len(low):
            p = _P(low[front[1]:], orig[front[1]:], front[0], p.sj)
    if term == '?':
        found = list(p.question(act, start))
    else:
        found = list(p.statement())
        if not frame and (shout or polite or p.t[0] not in COLLIDE):    # a bare "llega" could be "(he) arrives"
            found += p.request()
    readings = set()
    for d in found:
        try:
            readings.add(validate(Clause(**d, advs=advs, conn=conn, frame=frame,
                                         polite=polite and d['act'] == 'R')))
        except ValueError:
            pass
    if (shout or polite) and term != '?':
        # ¡Trae agua! and "trae agua, por favor" are requests
        readings = {r for r in readings if r.act == 'R'} or readings
    return readings.pop() if len(readings) == 1 else None


# "mando un mensaje" is TEXT, not SEND + a message.
for _lem in V['SEND']:
    if _lem['inf'] == V['TEXT'][0]['inf']:
        _lem['notobj'] = NP('MESSAGE', 'indef')

# Words that are never names; see guards.py.
from .guards import STOP as _STOP  # noqa: E402
KNOWN.update(_STOP[LANG])
