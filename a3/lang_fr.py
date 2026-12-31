"""French parser and renderer for A3.

render() is canonical: one fixed sentence per meaning. parse() accepts that sentence plus common
variants (intonation and inverted questions, "aller + infinitive", dropped "ne", in-situ "où/quand/quoi"),
and returns None unless exactly one reading accounts for every token. Nothing is guessed.

Canonical choices made to keep rendering and parsing one-to-one:
  persons      je, tu, il, elle, ça (IT; "c'est" before "est"), nous, vous (always plural), ils.
               Objects: me te le nous vous les before the verb; after a preposition moi toi ça nous vous eux.
  questions    "Est-ce que ...", "Où est-ce que ...", "Quand est-ce que ...", "Qu'est-ce que ...",
               and "De quoi est-ce que ..." for "avoir besoin de".
  determiners  def le/la/l'/les; indef un/une, plural "quelques"; bare = partitive du/de la/de l'/des,
               or the bare count "3 chiens"; mon/ton/notre; ce/cet/cette/ces.
               After "de" (besoin de, près de): def du/de la/de l'/des, bare "de pain", "de chiens".
               After a negation a bare direct object is "pas de pain", "pas d'eau".
               An invariable noun (rendez-vous) marks its bare plural after "de" with "plusieurs".
  relations    LOC "à" (au, aux), IN "dans", NEAR "près de", WITH "avec", HERE "ici", THERE "là-bas"
               ("y" before the verb is also read as THERE; plain "là" is not accepted).
               LOC + plain HOME is "chez moi / chez toi / chez lui ..." agreeing with the subject, or
               "au domicile" when the subject is a name or "ça". "chez" + another person is not parsed.
               marcher and conduire take "jusqu'à" (jusqu'au, jusqu'ici, jusque chez moi) for LOC.
               FROM is "depuis", except after the motion verbs in lex_fr.FROM_DE, where it is "de"
               ("je viens du parc"). Elsewhere "de" cannot be FROM: "je mange du pain" would also read
               "I eat from the bread". QUANT_OBJ verbs write a partitive object as "un peu de" / "plusieurs".
  negation     ne ... pas. A singular direct object after "pas de" is the partitive for MASS nouns
               ("pas d'eau") and the indefinite for the others ("pas de veste"); the unusual combinations
               keep their article ("pas une eau", "pas du chien"). Plural "pas de chiens" is the partitive.
  tenses       présent, futur simple, and for PAST the passé composé, except states (être, avoir, avoir
               besoin, vouloir as a verb, avoir froid, aller bien), which take the imparfait. Participles
               agree with the subject after être (masculine unless the subject is "elle" or a feminine
               noun; plural for nous, vous, ils and plural nouns) and with a preceding plural object
               pronoun after avoir. All agreement variants are accepted when parsing.
  where        WHERE + être with a noun or name subject is "Où est le chien ?".
  clock        N "à 7 h 30"; PM 24-hour "à 19 h 30"; AM "à 7 h 30 du matin"; the hours after noon and
               midnight "à midi 30", "à minuit 15", and on the hour "à midi pile", "à minuit pile".
  adverbs      déjà, toujours (STILL), aussi, peut-être, bientôt, seulement, parfois, probablement,
               presque follow the conjugated verb; maintenant, à nouveau, à la place,
               ensemble, sans aucun doute, tout le temps (ALWAYS) close the clause.
  let's        the nous imperative with no subject: "Mangeons.", "Appelons-le.", "N'attendons pas.",
               "Ne l'appelons pas.". A statement or question always has its subject "nous".
  reflexives   se rappeler, se passer, se reposer: "je me repose", "ça s'est passé", "repose-toi",
               "reposons-nous", "je peux me reposer". The pronoun must match the subject.
  if           "si" + indicative, elided only in "s'il" and "s'ils".
  frames       "je pense que", "j'espère que", "je sais que", "je suis sûr que" + the clause in the
               indicative, after any connector ("mais je pense qu'il ..."). "sûre" is accepted.
  stock        a stock phrase may end with a name: "Merci Ana." (a comma before the name is accepted).
               Question phrases ("Ça va ?", "Vraiment ?") are read only with a question mark.
"""
import re
from .concepts import RANK
from .model import Clause, NP, RELS, NAME_RE, validate
from .langbase import tokenize, cap, to12
from . import lex_fr as L

LANG = 'fr'
VOWELS = 'aàâäeéèêëiîïoôöuùûüœæh'     # every h-initial word in the lexicon has a mute h


def _vowel(word):
    return word[:1].lower() in VOWELS


# ---------- verbs ----------
FUT_END = ('ai', 'as', 'a', 'ons', 'ez', 'ont')


def _lemma(inf):
    if inf in L.CONJ:
        pres, fut, pp, aux, imp = L.CONJ[inf]
        pres = pres.split()
    elif inf.endswith('er'):
        s = inf[:-2]
        pres, fut, pp, imp = [s + e for e in ('e', 'es', 'e', 'ons', 'ez', 'ent')], inf, s + 'é', s + 'e'
        aux = 'E' if inf in L.ETRE_ER else 'A'
    else:
        s = inf[:-2]
        pres = [s + e for e in ('is', 'is', 'it', 'issons', 'issez', 'issent')]
        fut, pp, imp, aux = inf, s + 'i', s + 'is', 'A'
    impf = L.IMPARFAIT[inf].split() if inf in L.IMPARFAIT else None
    return dict(inf=inf, pres=pres, fut=[fut + e for e in FUT_END] if fut else None, pp=pp, aux=aux, imp=imp,
                impf=impf)


VLEM = dict(L.VERB)
DAT = {k: (v, (tuple(a.split()), tuple(b.split()))) for k, (v, a, b) in L.DATIVE.items()}
NOOBJ = {k: (v, (tuple(a.split()), tuple(b.split()))) for k, (v, a, b) in L.NO_OBJ.items()}
LEM = {inf: _lemma(inf) for inf in set(VLEM.values()) | set(L.MODAL.values()) | set(L.OBJ_VERB.values())
       | set(L.RECIPROCAL.values())
       | {v for v, _ in DAT.values()} | {v for v, _ in NOOBJ.values()}}
LEMMA_KEY = {inf: k for k, inf in VLEM.items() if k not in ('BE_AT', 'HAVE', 'NEED')}
OBJ_LEMMA = {inf: k for k, inf in L.OBJ_VERB.items()}
MODAL_LEMMA = {inf: m for m, inf in L.MODAL.items()}
SHOULD = L.SHOULD.split()

STATIVE = ('être', 'avoir', 'vouloir', 'savoir', 'connaître')              # PAST is the imparfait
FIN = {}          # finite form -> {person index: [(infinitive, PRES|FUT|COND|IMPF)]}
PART = {}         # past participle in any agreement -> infinitive
INF = {}          # infinitive -> infinitive
IMP = {}          # tu imperative -> infinitive


def _fin(word, person, inf, tense):
    hits = FIN.setdefault(word, {}).setdefault(person, [])
    assert not hits or (inf, tense) in hits or word in L.HOMOGRAPH, word
    if (inf, tense) not in hits:
        hits.append((inf, tense))


for _inf, _m in LEM.items():
    for _i, _w in enumerate(_m['pres']):
        _fin(_w, _i, _inf, 'PRES')
    for _i, _w in enumerate(_m['impf'] or ()):
        _fin(_w, _i, _inf, 'IMPF')
    if _inf in ('pouvoir', 'devoir'):
        continue
    for _i, _w in enumerate(_m['fut']):
        _fin(_w, _i, _inf, 'FUT')
    _forms = [_m['pp']] if _inf == 'être' else [_m['pp'] + e for e in ('', 'e', 's', 'es')]
    for _w in _forms:
        assert PART.setdefault(_w, _inf) == _inf, _w
    INF[_inf] = _inf
    if _inf != 'vouloir':
        assert IMP.setdefault(_m['imp'], _inf) == _inf, _m['imp']
for _i, _w in enumerate(SHOULD):
    _fin(_w, _i, 'devoir', 'COND')


# ---------- nouns ----------
def _plural(w):
    if w[-1] in 'sxz':
        return w
    if w.endswith(('eau', 'au', 'eu')):
        return w + 'x'
    if w.endswith('al'):
        return w[:-2] + 'aux'
    return w + 's'


NOUN = {}                 # key -> (singular, plural, gender)
NOUN_SURF = {}            # tokens -> (key, gender, {False: singular, True: plural} membership)
for _k, _s in L.NOUN.items():
    for _n, _var in enumerate(_s.split('/')):
        _g, _, _forms = _var.partition(':')
        _sg, _, _pl = _forms.partition('|')
        _pl = _pl or _plural(_sg)
        if _n == 0:
            NOUN[_k] = (_sg, _pl, _g)
        for _w, _plur in ((_sg, False), (_pl, True)):
            _hit = NOUN_SURF.setdefault(tuple(_w.split()), (_k, _g, set()))
            assert _hit[:2] == (_k, _g), _w
            _hit[2].add(_plur)
NOUN_MAXLEN = max(map(len, NOUN_SURF))


# ---------- adjectives ----------
def _adj_forms(spec):
    """-> (before the noun?, (masc, fem, masc plural, fem plural), masculine-before-vowel form or None)"""
    pre = spec.startswith('<')
    spec = spec.lstrip('<')
    if spec.startswith('='):
        return pre, (spec[1:],) * 4, None
    f = spec.split(',')
    m = f[0]
    fem = f[1] if len(f) > 1 else (m if m.endswith('e') else m + 'e')
    mpl = f[2] if len(f) > 2 else (m if m[-1] in 'sx' else m + 's')
    fpl = f[3] if len(f) > 3 else fem + 's'
    return pre, (m, fem, mpl, fpl), (f[4] if len(f) > 4 else None)


ADJF = {}                 # key -> canonical forms
ADJ_SURF = {}             # tokens -> key
for _k, _s in L.ADJ.items():
    for _n, _var in enumerate(_s.split('/')):
        _pre, _forms, _mv = _adj_forms(_var)
        if _n == 0:
            ADJF[_k] = (_pre, _forms, _mv)
        for _w in _forms + ((_mv,) if _mv else ()):
            assert ADJ_SURF.setdefault(tuple(_w.split()), _k) == _k, _w
ATTRF = {k: _adj_forms(v) for k, v in L.ADJ_ATTR.items()}
ATTR_SURF = {toks: k for toks, k in ADJ_SURF.items() if k not in ATTRF}      # adjectives next to a noun
for _k, (_pre, _forms, _mv) in ATTRF.items():
    for _w in _forms:
        assert ATTR_SURF.setdefault(tuple(_w.split()), _k) == _k, _w
        assert ADJ_SURF.setdefault(tuple(_w.split()), _k) == _k, _w
ADJ_ANIMATE = {k: _adj_forms(v)[1] for k, v in L.ADJ_ANIMATE.items()}
IDIOM_SURF = {(verb, word): k for k, (verb, word) in L.ADJ_IDIOM.items()}


# ---------- tokens ----------
_ELIDED = re.compile(r"(qu|[jnmtldcs])'(.*)", re.I | re.S)
INVERTED = {'je', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles'}
PREVERB = {'ne', 'me', 'te', "t'", 'se', 'le', "l'", 'nous', 'vous', 'les'}
KEEP = set()              # hyphenated words that are one token: peut-être, rendez-vous, après-midi ...


def _pieces(tok, term, out):
    """Split one token into (lowercase word, original or None) pairs appended to out.
    Returns the subject pronoun of a verb-subject inversion ("es-tu"), if this token was one."""
    w = tok.replace('’', "'")
    if w.lower().startswith("jusqu'"):                   # jusqu'au, jusqu'à, jusqu'ici
        out.append(('jusque', None))
        w = w[6:]
        if not w:
            return None
    while True:
        m = _ELIDED.fullmatch(w)
        if not m or w.lower() in KEEP:
            break
        word = L.ELISION[m[1].lower()]
        if word == 'si' and m[2].lower() not in ('il', 'ils'):
            word = 'se'                                  # "s'il" is "si il"; "s'est" is "se est"
        out.append((word, None))
        w = m[2]
        if not w:
            return None
    lw = w.lower()
    if '-' in lw and lw not in KEEP and lw not in L.TYPO:
        parts = w.split('-')
        pron = None
        if term == '?' and len(parts) in (2, 3) and parts[-1].lower() in INVERTED and (
                len(parts) == 2 or parts[1].lower() == 't'):
            pron, parts = parts[-1].lower(), parts[:1]
        for part in parts:
            if part:
                _pieces(part, '', out)
        return pron
    if lw in L.TYPO:
        out.extend((x, None) for x in L.TYPO[lw].split())
    else:
        out.append((lw, w))
    return None


def _norm(body, term='.'):
    """-> (lowercase tokens, originals, inverted?) or None."""
    out, inverted = [], False
    for tok in tokenize(body):
        if tok == ',':
            continue
        pron = _pieces(tok, term, out)
        if pron:
            if inverted:
                return None
            inverted = True
            p = len(out) - 1                     # the verb; the pronoun goes in front of its clitics
            while p > 0 and out[p - 1][0] in PREVERB:
                p -= 1
            out.insert(p, (pron, None))
    return [w for w, _ in out], [o for _, o in out], inverted


def _words(s):
    return tuple(_norm(s)[0])


for _table in (L.NOUN, L.ADJ, L.ADV, L.TIME):
    for _s in _table.values():
        KEEP.update(w.lower() for w in re.split(r"[ /|:,]", _s) if '-' in w)
KEEP.update(['là-bas', 'après-midi'])


def _surf(table):
    canon = {k: s.split('/')[0] for k, s in table.items()}
    index = {}
    for k, s in table.items():
        for w in s.split('/'):
            assert index.setdefault(_words(w), k) == k, w
    return canon, index


ADV_W, ADV_SURF = _surf(L.ADV)
TIME_W, TIME_SURF = _surf(L.TIME)
INTJ_W, INTJ_SURF, INTJ_Q = {}, {}, set()             # INTJ_Q: stock phrases that are questions
for _k, _s in L.INTJ.items():
    for _n, _w in enumerate(_s.split('/')):
        _q = _w.endswith('?')
        _w = _w.rstrip(' ?')
        assert _q == (_k in INTJ_Q) or _n == 0, _w
        if _n == 0:
            INTJ_W[_k] = _w
            if _q:
                INTJ_Q.add(_k)
        assert INTJ_SURF.setdefault(tuple(_norm(_w, '?' if _q else '.')[0]), _k) == _k, _w
FRAME_W = {k: s.split('/')[0].split() for k, s in L.FRAME.items()}
FRAME_SURF = {_words(w): k for k, s in L.FRAME.items() for w in s.split('/')}
REFL_W = ('me', 'te', 'se', 'nous', 'vous', 'se')    # reflexive pronoun by person index
RECIP_KEY = {inf: k for k, inf in L.RECIPROCAL.items()}
REFL = L.REFLEXIVE | set(RECIP_KEY)
FLEX = L.BODY_REFL                                   # reflexive in some uses only
POSS = {'1S': 'my', '2S': 'your', '1P': 'our'}
BLOCKED = {_words(s) for s in L.BLOCKED}
TIME_MAXLEN = max(map(len, TIME_SURF))
ADV_MAXLEN = max(map(len, ADV_SURF))
UNIT_W = {k: s.split('/')[0] for k, s in L.UNIT.items()}
UNIT_SURF = {}
for _k, _s in L.UNIT.items():
    for _w in _s.split('/'):
        UNIT_SURF[_w] = _k
        UNIT_SURF[_w + 's'] = _k
CONJ = {w: k for k, s in L.CONN.items() for w in s.split('/')}
CONN_W = {k: s.split('/')[0] for k, s in L.CONN.items()}
POLITE = ['si', 'il', 'te', 'plaît']

SUBJ_W = {'1S': 'je', '2S': 'tu', '3SM': 'il', '3SF': 'elle', 'IT': 'ça', '1P': 'nous', '2P': 'vous', '3P': 'ils'}
SUBJ_SURF = {'je': ('1S', 0), 'tu': ('2S', 1), "t'": ('2S', 1), 'il': ('3SM', 2), 'elle': ('3SF', 2),
             'ça': ('IT', 2), 'cela': ('IT', 2), 'on': ('1P', 2), 'nous': ('1P', 3), 'vous': ('2P', 4), 'ils': ('3P', 5),
             'elles': ('3P', 5)}
PERSON = {'1S': 0, '2S': 1, '3SM': 2, '3SF': 2, 'IT': 2, '1P': 3, '2P': 4, '3P': 5}
CLIT_W = {'1S': 'me', '2S': 'te', 'IT': 'le', '1P': 'nous', '2P': 'vous', '3P': 'les'}
CLIT = {'me': '1S', 'te': '2S', "t'": '2S', 'le': 'IT', "l'": 'IT', 'nous': '1P', 'vous': '2P', 'les': '3P'}
IMP_CLIT_W = {'1S': 'moi', '2S': 'toi', 'IT': 'le', '1P': 'nous', '2P': 'vous', '3P': 'les'}
IMP_CLIT = {'moi': '1S', 'le': 'IT', 'nous': '1P', 'vous': '2P', 'les': '3P', 'leur': 'D3P', 'lui': 'DIT'}
LETS_CLIT = {'toi': '2S', 'le': 'IT', 'vous': '2P', 'les': '3P', 'leur': 'D3P', 'lui': 'DIT'}
DAT_W = {'3P': 'leur', 'IT': 'lui'}                  # indirect object pronouns that differ
DAT_CLIT = {'leur': 'D3P', 'lui': 'DIT'}             # read as markers, resolved by the dative verbs
DISJ_W = {'1S': 'moi', '2S': 'toi', 'IT': 'ça', '1P': 'nous', '2P': 'vous', '3P': 'eux'}
DISJ = {'moi': '1S', 'toi': '2S', 'ça': 'IT', 'cela': 'IT', 'nous': '1P', 'vous': '2P', 'eux': '3P', 'elles': '3P'}
# determiner -> (det, plural?, gender it requires or None)
DETS = {'le': ('def', 0, 'm'), 'la': ('def', 0, 'f'), "l'": ('def', 0, None), 'les': ('def', 1, None),
        'un': ('indef', 0, 'm'), 'une': ('indef', 0, 'f'), 'quelques': ('indef', 1, None),
        'du': ('bare', 0, 'm'), 'des': ('bare', 1, None),
        'mon': ('my', 0, None), 'ma': ('my', 0, 'f'), 'mes': ('my', 1, None),
        'ton': ('your', 0, None), 'ta': ('your', 0, 'f'), 'tes': ('your', 1, None),
        'notre': ('our', 0, None), 'nos': ('our', 1, None),
        'ce': ('this', 0, 'm'), 'cet': ('this', 0, 'm'), 'cette': ('this', 0, 'f'), 'ces': ('this', 1, None)}
CHEZ = {'moi', 'toi', 'lui', 'elle', 'nous', 'vous', 'eux', 'elles'}
PREP_W = {'IN': 'dans', 'FROM': 'depuis', 'WITH': 'avec'}
PREPS = {'dans': 'IN', 'depuis': 'FROM', 'avec': 'WITH'}
MID = L.ADV_MID

KNOWN = set()
for _index in (NOUN_SURF, ADJ_SURF, ADV_SURF, TIME_SURF, INTJ_SURF):
    for _toks in _index:
        KNOWN.update(_toks)
for _s in L.CONN.values():
    KNOWN.update(_s.replace('/', ' ').split())
KNOWN.update(FIN, PART, INF, IMP, UNIT_SURF, SUBJ_SURF, CLIT, DISJ, DETS, PREPS, L.NUMWORD, L.TYPO, POLITE,
             L.ELISION.values(), LEM, REFL_W, DAT_CLIT, (w for _, cs in list(DAT.values()) + list(NOOBJ.values())
                                                         for c in cs for w in c), (w for f in FRAME_SURF for w in f),
             (word for _, word in L.ADJ_IDIOM.values()),
             'ne pas à au aux de des du près côté chez ici là là-bas besoin est ce que quoi où quand '
             'plusieurs peu pile midi minuit jusque lui pendant h heure heures matin soir après-midi cela ça y en'.split())



# ---------- rendering ----------
def _agr(subj):
    """-> (person index, feminine?, plural?)"""
    if isinstance(subj, str):
        return PERSON[subj], subj == '3SF', subj in ('1P', '2P', '3P')
    if isinstance(subj, NP):
        return (5 if subj.num >= 1 else 2), _noun(subj)[2] == 'f', subj.num >= 1
    return 2, False, False


def _noun(np):
    """-> (singular, plural, gender) of the form this noun phrase uses."""
    alt = L.NOUN_COUNTED.get(np.head)
    if alt and not (np.num == 0 and np.det in ('def', 'bare', 'this')):
        return alt, _plural(alt), NOUN_SURF[(alt,)][1]
    return NOUN[np.head]


def _chez(subj):
    """The pronoun that makes "chez ..." the subject's own home, or None when French has no safe one
    (a name has no known gender; "ça" has no home)."""
    if isinstance(subj, str):
        return {'1S': 'moi', '2S': 'toi', '3SM': 'lui', '3SF': 'elle', '1P': 'nous', '2P': 'vous',
                '3P': 'eux'}.get(subj)
    if isinstance(subj, NP):
        fem = _noun(subj)[2] == 'f'
        return ('elles' if fem else 'eux') if subj.num >= 1 else ('elle' if fem else 'lui')
    return None


HOME = NP('HOME')


def _animate(subj):
    if isinstance(subj, str):
        return subj != 'IT'
    return subj.head in L.ANIMATE if isinstance(subj, NP) else True


def _reflexive(lemma, subj, obj):
    """Is this verb written with a reflexive pronoun for this subject and object?"""
    if lemma in REFL:
        return True
    if lemma in L.BODY_REFL:
        return isinstance(obj, NP) and obj.head in L.BODY and isinstance(subj, str) and obj.det == POSS.get(subj)
    return False


def _animate_value(v):
    if isinstance(v, NP):
        return v.head in L.ANIMATE
    return v[0] == 'name' or v[1] != 'IT'


def r_np(np, ctx='n'):
    """Noun phrase as a list of words. ctx 'de' / 'a': governed by "de" / "à", which is included."""
    sg, pl, g = _noun(np)
    plur, fem = np.num >= 1, g == 'f'
    noun = pl if plur else sg
    core = [str(np.num)] if np.num >= 2 else []
    if np.adj:
        pre, forms, mv = ATTRF.get(np.adj) or ADJF[np.adj]
        form = forms[fem + 2 * plur]
        if pre and tuple(f'{form} {noun}'.split()) not in NOUN_SURF:      # "petit déjeuner" is breakfast
            if mv and not fem and not plur and _vowel(noun):
                form = mv                                   # nouvel hôtel, vieil ami
            core += [form, noun]
        else:
            core += [noun, form]
    else:
        core.append(noun)
    v = _vowel(core[0])
    d = np.det
    if d == 'def':
        det = 'les' if plur else "l'" if v else 'la' if fem else 'le'
        if ctx == 'de' and det in ('le', 'les'):
            return ['du' if det == 'le' else 'des'] + core
        if ctx == 'a' and det in ('le', 'les'):
            return ['au' if det == 'le' else 'aux'] + core
        words = [det] + core
    elif d == 'indef':
        if ctx == 'neg' and not plur and np.head not in L.MASS:
            return ['de'] + core                            # "pas de veste": un/une becomes de
        words = ['quelques' if plur else 'une' if fem else 'un'] + core
    elif d == 'bare':
        if ctx == 'q' and np.num < 2:                       # object of a QUANT_OBJ verb
            return (['plusieurs'] if plur else ['un', 'peu', 'de']) + core
        if ctx == 'de' and np.num < 2 or ctx == 'neg' and (plur and np.num < 2 or not plur and np.head in L.MASS):
            # "besoin de pain", "près de chiens": the partitive article drops after "de". An invariable
            # noun would then hide its number, so its plural is marked with "plusieurs".
            # After a negation the same happens to a direct object: "pas d'eau", "pas de chiens". There
            # a singular "de" is the partitive only for MASS nouns; for the others it is "not a ...".
            return ['de'] + (['plusieurs'] if plur and sg == pl else []) + core
        if np.num >= 2:
            words = core
        elif plur:
            words = ['des'] + core
        else:
            words = ['du'] + core if not fem and not v else ['de', "l'" if v else 'la'] + core
    elif d == 'this':
        words = ['ces' if plur else 'cette' if fem else 'cet' if v else 'ce'] + core
    else:
        stem = {'my': 'm', 'your': 't'}.get(d)
        if stem:
            words = [stem + ('es' if plur else 'a' if fem and not v else 'on')] + core
        else:
            words = ['nos' if plur else 'notre'] + core
    for i in range(len(words) - 1):
        if words[i] == "l'":
            words[i:i + 2] = ["l'" + words[i + 1]]
            break
    return ({'de': ['de'], 'a': ['à']}.get(ctx, [])) + words


def r_value(v, ctx='n'):
    if isinstance(v, NP):
        return r_np(v, ctx)
    word = v[1] if v[0] == 'name' else DISJ_W[v[1]]
    return ({'de': ['de'], 'a': ['à']}.get(ctx, [])) + [word]


def r_time(t):
    if t[0] == 't':
        return TIME_W[t[1]]
    if t[0] in ('in', 'for'):
        return f"{'dans' if t[0] == 'in' else 'pendant'} {t[1]} {UNIT_W[t[2]]}{'s' if t[1] != 1 else ''}"
    _, h, m, period = t
    tail = ''
    if h == 12 and period != 'N':
        # The hour after midnight or noon: "à minuit 15", "à midi 30". On the hour it is "à midi pile",
        # because plain "à midi" is the AT_NOON concept and "à 12 h" is 12 with no period given.
        return ('à minuit' if period == 'AM' else 'à midi') + (f" {m:02d}" if m else ' pile')
    if period == 'AM':
        tail = ' du matin'
    elif period == 'PM':
        h += 12
    return f"à {h} h" + (f" {m:02d}" if m else '') + tail


ELIDABLE = {'je': "j'", 'ne': "n'", 'me': "m'", 'te': "t'", 'le': "l'", 'de': "d'", 'que': "qu'",
            'jusque': "jusqu'", 'se': "s'"}


def _join(words):
    out, i = [], 0
    while i < len(words):
        w = words[i]
        if w == 'si' and words[i + 1:i + 2] in (['il'], ['ils']):
            out.append("s'" + words[i + 1])              # s'il, s'ils, but "si elle"
            i += 2
        elif w in ELIDABLE and i + 1 < len(words) and _vowel(words[i + 1]):
            out.append(ELIDABLE[w] + words[i + 1])
            i += 2
        else:
            out.append(w)
            i += 1
    return ' '.join(out)


def render(item):
    if not isinstance(item, Clause):
        validate(item)
        if item[0] != 'intj':
            return item[-1]
        text = cap(INTJ_W[item[1]]) + (' ' + item[2] if len(item) == 3 else '')     # "Merci Ana."
        return text + (' ?' if item[1] in INTJ_Q else '.')
    c = validate(item)
    kind, key = c.pred
    pi, fem, plur = _agr(c.subj)
    comp, dative = [], False
    if kind == 'a':
        idiom = L.ADJ_IDIOM.get(key)
        if idiom and (_animate(c.subj) or key in L.IDIOM_ALL):
            lemma, comp = idiom[0], [idiom[1]]              # j'ai froid, je vais bien
        else:
            lemma = 'être'
            forms = ADJ_ANIMATE[key] if key in ADJ_ANIMATE and _animate(c.subj) else ADJF[key][1]
            comp = [L.ADJ_PRED[key] if key in L.ADJ_PRED else forms[fem + 2 * plur]]
    elif key == 'NEED':
        lemma, comp = 'avoir', ['besoin']
    elif key in DAT and c.obj is not None and (key not in L.DATIVE_ANIMATE or _animate_value(c.obj)):
        dative = True                                       # je rends visite à Ana, je lui envoie un SMS
        lemma, comp = DAT[key][0], [L.SURFACE.get(w, w) for w in DAT[key][1][c.neg]]
    elif key in NOOBJ and c.obj is None:
        lemma, comp = NOOBJ[key][0], [L.SURFACE.get(w, w) for w in NOOBJ[key][1][c.neg]]
    elif key in L.OBJ_VERB and c.obj is not None:
        lemma = L.OBJ_VERB[key]
    elif key in L.RECIPROCAL and c.obj is None and plur:
        lemma = L.RECIPROCAL[key]                           # nous nous retrouvons
    else:
        lemma = VLEM[key]
    m = LEM[lemma]

    refl = _reflexive(lemma, c.subj, c.obj)
    if refl and lemma in L.BODY_REFL:
        c = c._replace(obj=c.obj._replace(det='def'))       # je me suis cassé la jambe
    aux = 'E' if refl else m['aux']
    clit, objw = None, []
    if c.obj is not None:
        if dative:
            if not isinstance(c.obj, NP) and c.obj[0] == 'pro':
                clit = c.obj[1]
            else:
                objw = r_value(c.obj, 'a')
        elif key == 'NEED':
            objw = r_value(c.obj, 'de')
        elif not isinstance(c.obj, NP) and c.obj[0] == 'pro':
            clit = c.obj[1]
        else:
            objw = r_value(c.obj, 'q' if key in L.QUANT_OBJ else 'neg' if c.neg else 'n')
    mid = [ADV_W[a] for a in c.advs if a in MID]
    end = [ADV_W[a] for a in c.advs if a not in MID]
    ne, pas = (['ne'], ['pas']) if c.neg else ([], [])
    cl = [dative and DAT_W.get(clit) or CLIT_W[clit]] if clit else []
    if refl:
        cl = [REFL_W[pi]] + cl                              # je me le rappelle

    if c.act in ('R', 'LETS'):
        # tu / nous imperative: "Attends-moi.", "Appelons-le.", "Repose-toi.", "Ne l'appelons pas."
        verb, own = (m['imp'], '-toi') if c.act == 'R' else (m['pres'][3], '-nous')
        if c.neg:
            head = ['ne'] + cl + [verb, 'pas'] + mid
        else:
            post = dative and DAT_W.get(clit) or IMP_CLIT_W[clit] if clit else None
            head = [verb + ('-' + post if clit else '') + (own if refl else '')] + mid
    else:
        if c.modal:
            fin = SHOULD[pi] if c.modal == 'SHOULD' else LEM[L.MODAL[c.modal]]['pres'][pi]
            group = ne + [fin] + pas + mid + cl + [m['inf']]
        elif c.tense == 'PAST' and (lemma in STATIVE or kind == 'a'):
            group = ne + cl + [m['impf'][pi]] + pas + mid       # a past state: j'étais, j'avais, j'allais bien
        elif c.tense == 'PAST':
            pp = m['pp']
            if lemma != 'être' and lemma not in L.NO_AGREE and lemma not in L.BODY_REFL:
                e, s = (fem, plur) if aux == 'E' else (False, clit in ('1P', '2P', '3P') and not dative)
                pp += 'e' if e else ''
                pp += 's' if s and not pp.endswith('s') else ''
            group = ne + cl + [LEM['être' if aux == 'E' else 'avoir']['pres'][pi]] + pas + mid + [pp]
        else:
            group = ne + cl + [(m['pres'] if c.tense == 'PRES' else m['fut'])[pi]] + pas + mid
        subj = [SUBJ_W[c.subj]] if isinstance(c.subj, str) else r_value(c.subj)
        if c.subj == 'IT':
            if group[0] in ('est', 'était'):
                subj, group = [], ["c'" + group[0]] + group[1:]
            elif group[0] == 'ne' and group[1] in ('est', 'était'):
                subj = ['ce']
        if c.act == 'WHAT':
            wh = ['de', 'quoi', 'est-ce', 'que'] if key == 'NEED' else ["qu'est-ce", 'que']
        else:
            wh = {'Q': ['est-ce', 'que'], 'WHERE': ['où', 'est-ce', 'que'], 'WHEN': ['quand', 'est-ce', 'que']
                  }.get(c.act, [])
        head = wh + subj + group
        if c.act == 'WHERE' and c.pred == ('v', 'BE_AT') and not c.modal and not mid and not isinstance(c.subj, str):
            head = ['où'] + group + subj                    # "Où est le chien ?"

    jusque = ['jusque'] if kind == 'v' and key in L.JUSQUE else []
    words = (CONN_W[c.conn].split() if c.conn else []) + (FRAME_W[c.frame] if c.frame else []) + head + comp + objw
    for rel, val in c.pps:
        if rel == 'LOC':
            words += jusque
            if val == HOME and _chez(c.subj):
                words += ['chez', _chez(c.subj)]            # the subject's own home
            else:
                words += ['ici'] if val == 'HERE' else ['là-bas'] if val == 'THERE' else r_value(val, 'a')
        elif rel == 'NEAR':
            words += ['près'] + r_value(val, 'de')
        elif rel == 'FROM' and key in L.FROM_DE and kind == 'v':
            words += r_value(val, 'de')
        else:
            words += [PREP_W[rel]] + r_value(val)
    if c.time:
        words.append(r_time(c.time))
    words += end
    text = _join(words)
    if c.subj == 'IT' and text.startswith('ça ') and (
            _words(text) in INTJ_SURF or _words(text)[:-1] in INTJ_SURF and c.obj and c.obj[0] == 'name'):
        text = 'cela' + text[2:]                            # "Ça marche." is the stock phrase OK
    text = cap(text)
    if c.polite:
        text += ", s'il te plaît"
    return text + (' ?' if c.act in ('Q', 'WHERE', 'WHEN', 'WHAT') else '.')


# ---------- parsing ----------
class _P:
    def __init__(self, low, orig):
        self.t, self.o, self.n = low, orig, len(low)
        self.post = True                                 # read an adjective after the noun

    def at(self, j):
        return self.t[j] if 0 <= j < self.n else None

    def num(self, j, one_ok=False):
        w = self.at(j)
        if w is None:
            return None
        v = int(w) if w.isdigit() and len(w) <= 5 else L.NUMWORD.get(w)
        if v is None and one_ok and w in ('un', 'une'):
            v = 1
        return v

    def body(self, j, det, pl, g=None, counted=False, invariable=False):
        """Noun phrase after its determiner: [count] [adjective] noun [adjective].
        pl: 0 singular, 1 plural, None when only the noun itself can tell."""
        t, n = self.t, self.n
        qty = self.num(j) if pl != 0 else None
        if qty is not None:
            if qty < 2 or det == 'indef' or invariable:
                return None
            j += 1
        elif counted:
            return None
        for pre in (0, 2, 1):                            # noun first: "petit déjeuner" is one noun
            adj, k = None, j
            if pre:
                adj = ATTR_SURF.get(tuple(t[k:k + pre]))
                if not adj:
                    continue
                k += pre
            for length in range(min(NOUN_MAXLEN, n - k), 0, -1):
                hit = NOUN_SURF.get(tuple(t[k:k + length]))
                if not hit:
                    continue
                head, gender, numbers = hit
                k += length
                if adj is None and self.post:
                    for post in (2, 1):
                        adj = ATTR_SURF.get(tuple(t[k:k + post]))
                        if adj:
                            k += post
                            break
                if g and g != gender or invariable and len(numbers) < 2:
                    return None
                if qty is not None or pl == 1:
                    plural = True
                elif pl == 0:
                    plural = False
                else:
                    plural = False not in numbers
                if plural not in numbers:
                    return None
                return NP(head, det, qty if qty is not None else int(plural), adj), k
        return None

    def np(self, j, ctx='n'):
        w, x = self.at(j), self.at(j + 1)
        if w is None:
            return None
        if ctx == 'de':                                  # after "besoin" or "près": du, des, de ...
            if w in ('du', 'des'):
                return self.body(j + 1, 'def', int(w == 'des'), 'm' if w == 'du' else None)
            if x in ('la', "l'"):
                return self.body(j + 2, 'def', 0, 'f' if x == 'la' else None)
            if x == 'plusieurs':
                return self.body(j + 2, 'bare', 1, invariable=True)
            if x in DETS:
                return None if x in ('le', 'les', 'du', 'des') else self.np(j + 1)
            return self.body(j + 1, 'bare', None)
        if ctx == 'a':                                   # au, aux, à ...
            if w in ('au', 'aux'):
                return self.body(j + 1, 'def', int(w == 'aux'), 'm' if w == 'au' else None)
            return None if x in ('le', 'les') else self.np(j + 1)
        if ctx == 'q':                                   # object of a FROM_DE verb
            if self.t[j:j + 3] == ['un', 'peu', 'de']:
                return self.body(j + 3, 'bare', 0)
            if w == 'plusieurs':
                return self.body(j + 1, 'bare', 1)
            r = self.np(j)
            return None if r and r[0].det == 'bare' and r[0].num < 2 else r
        if ctx == 'neg' and w == 'de' and x not in DETS:     # "pas de pain", "pas de chiens", "pas de veste"
            if x == 'plusieurs':
                return self.body(j + 2, 'bare', 1, invariable=True)
            r = self.body(j + 1, 'bare', None)
            if r and r[0].num == 0 and r[0].head not in L.MASS:
                r = r[0]._replace(det='indef'), r[1]
            return r
        if w == 'de' and x in ('la', "l'"):
            return self.body(j + 2, 'bare', 0, 'f' if x == 'la' else None)
        if w in DETS:
            det, pl, g = DETS[w]
            if w == 'des' and self.num(j + 1) is not None:
                return None
            return self.body(j + 1, det, pl, g)
        return self.body(j, 'bare', 1, counted=True)

    def name(self, i):
        o = self.o[i] if i < self.n else None
        if o and o[0].isupper() and self.t[i] not in KNOWN and NAME_RE.fullmatch(o):
            return ('name', o), i + 1
        return None

    def value(self, j, ctx='n', pro=False, obj=False):
        """A participant at j. ctx 'de' / 'a': j is at de|du|des / à|au|aux.
        pro: stressed pronouns allowed. obj: "ça" allowed as a direct object."""
        w = self.at(j)
        if w is None:
            return None
        k = j
        if ctx == 'de':
            if w not in ('de', 'du', 'des'):
                return None
            k = j + 1 if w == 'de' else None
        elif ctx == 'a':
            if w not in ('à', 'au', 'aux'):
                return None
            k = j + 1 if w == 'à' else None
        if k is not None and k < self.n:
            if pro and self.t[k] in DISJ:
                return ('pro', DISJ[self.t[k]]), k + 1
            if obj and self.t[k] == 'ça':
                return ('pro', 'IT'), k + 1
            name = self.name(k)
            if name:
                return name
        return self.np(j, ctx)

    def subjects(self, i):
        """Yields (subject, person index, next)."""
        w = self.at(i)
        if w is None:
            return
        if w in SUBJ_SURF:
            yield SUBJ_SURF[w] + (i + 1,)
            return
        if w == 'ce' and (self.at(i + 1) in ('est', 'était') or
                          self.at(i + 1) == 'ne' and self.at(i + 2) in ('est', 'était')):
            yield 'IT', 2, i + 1                         # c'est, ce n'est pas
        v = self.value(i)
        self.post = False                                # "le chien court": "court" is the verb
        bare = self.value(i)
        self.post = True
        for v in [v] + ([bare] if bare != v else []):
            if v:
                yield v[0], (5 if isinstance(v[0], NP) and v[0].num >= 1 else 2), v[1]

    def clitic(self, j, pi=None):
        """Yields (object pronoun or None, next, "y" present?, reflexive?). "y" is the place THERE.
        pi: the subject's person index, whose reflexive pronoun may come first ("je me le rappelle")."""
        starts = [(False, j)]
        if pi is not None and self.at(j) in (REFL_W[pi], "t'" if pi == 1 else None):
            starts.append((True, j + 1))
        for refl, j in starts:
            w = self.at(j)
            for clit, k in [(None, j)] + ([(CLIT[w], j + 1)] if w in CLIT else []) + (
                    [(DAT_CLIT[w], j + 1)] if w in DAT_CLIT else []):
                yield clit, k, False, refl
                if self.at(k) == 'y':
                    yield clit, k + 1, True, refl

    @staticmethod
    def there(found, y, lemma):
        for d in found:
            if not y:
                yield d
            elif lemma != 'avoir' and not any(r == 'LOC' for r, _ in d['pps']):   # "il y a" is not "he has"
                yield dict(d, pps=(('LOC', 'THERE'),) + d['pps'])

    def time_at(self, j):
        t, n = self.t, self.n
        if t[j] == 'à' and self.at(j + 1) in ('midi', 'minuit') and j + 2 < n:    # à midi 30, à minuit pile
            mi = 0 if t[j + 2] == 'pile' else int(t[j + 2]) if re.fullmatch(r'\d\d?', t[j + 2]) else None
            if mi is not None and (t[j + 2] == 'pile' or 1 <= mi <= 59):
                return ('at', 12, mi, 'PM' if t[j + 1] == 'midi' else 'AM'), j + 3
        for length in range(min(TIME_MAXLEN, n - j), 0, -1):
            key = TIME_SURF.get(tuple(t[j:j + length]))
            if key:
                return ('t', key), j + length
        if t[j] in ('dans', 'pendant') and self.at(j + 2) in UNIT_SURF:
            v = self.num(j + 1, one_ok=True)
            if v is not None and v >= 1:
                return ('in' if t[j] == 'dans' else 'for', v, UNIT_SURF[t[j + 2]]), j + 3
        if t[j] == 'à' and j + 1 < n:
            m = re.fullmatch(r'(\d{1,2})(?::(\d\d))?', t[j + 1])
            if not m:
                return None
            h, mi, k = int(m[1]), int(m[2] or 0), j + 2
            if self.at(k) in ('h', 'heure', 'heures'):   # 7 h, 7 h 30, 7h30
                k += 1
                if m[2] is None and k < n and re.fullmatch(r'\d\d?', t[k]):
                    mi, k = int(t[k]), k + 1
            elif m[2] is None:
                return None                              # "à 7" alone could start "à 7 ponts"
            period = None
            if t[k:k + 2] == ['du', 'matin']:
                period, k = 'AM', k + 2
            elif t[k:k + 2] == ['du', 'soir']:
                period, k = 'PM', k + 2
            elif t[k:k + 3] == ['de', "l'", 'après-midi']:
                period, k = 'PM', k + 3
            if h > 23 or mi > 59:
                return None
            hp = to12(h, period)
            if hp:
                return ('at', hp[0], mi, hp[1]), k
        return None

    def tail(self, j, key=None):
        """Everything after the object: prepositional phrases and one time, in any order.
        key: the verb. After FROM_DE verbs "de ..." is FROM; JUSQUE verbs need "jusque" before their place.
        "chez moi" comes back as the place ('chez', 'moi') for main() to check against the subject."""
        t, n, pps, time = self.t, self.n, {}, None
        from_de, jusque = key in L.FROM_DE, key in L.JUSQUE
        while j < n:
            r = self.time_at(j)
            if r:
                if time:
                    return None
                time, j = r
                continue
            w = t[j]
            if w == 'jusque' and not jusque or jusque and t[j:j + 2] != ['à', 'côté'] and w in (
                    'ici', 'là-bas', 'chez', 'à', 'au', 'aux'):
                return None                              # "marcher à la gare" is not "to the station"
            if w == 'jusque':
                j += 1
                w = self.at(j)
                if w not in ('ici', 'là-bas', 'chez', 'à', 'au', 'aux') or t[j:j + 2] == ['à', 'côté']:
                    return None
            if w == 'ici':
                rel, v = 'LOC', ('HERE', j + 1)
            elif w == 'chez' and self.at(j + 1) in CHEZ:
                rel, v = 'LOC', (('chez', t[j + 1]), j + 2)
            elif w == 'là-bas':
                rel, v = 'LOC', ('THERE', j + 1)
            elif w == 'près':
                rel, v = 'NEAR', self.value(j + 1, 'de', pro=True)
            elif t[j:j + 2] == ['à', 'côté']:
                rel, v = 'NEAR', self.value(j + 2, 'de', pro=True)
            elif w in ('à', 'au', 'aux'):
                rel, v = 'LOC', self.value(j, 'a', pro=True)
            elif t[j:j + 2] == ['de', 'chez']:           # "de chez le vétérinaire"
                rel, v = 'FROM', self.value(j + 2, pro=True)
            elif w in PREPS:
                rel, v = PREPS[w], self.value(j + 1, pro=True)
            elif from_de and w in ('de', 'du', 'des'):
                rel, v = 'FROM', self.value(j, 'de', pro=True)
            else:
                return None
            if not v or rel in pps:
                return None
            pps[rel], j = v
        return tuple(sorted(pps.items(), key=lambda p: RELS.index(p[0]))), time

    def rest(self, m, clit, ctx='n', from_de=None):
        """Object and tail after the main verb. Yields (obj, pps, time).
        ctx: how the object is written: 'de' after "besoin", 'q' for FROM_DE verbs, 'neg' after "pas"."""
        if clit:
            tl = self.tail(m, from_de)
            if tl:
                yield (('pro', clit),) + tl
            return
        tl = self.tail(m, from_de)
        if tl:
            yield (None,) + tl
        v = self.value(m, ctx, pro=ctx == 'de', obj=ctx != 'de')
        if v:
            tl = self.tail(v[1], from_de)
            if tl:
                yield (v[0],) + tl

    def main(self, base, lemma, tense, modal, clit, m):
        """The main verb (finite, participle or infinitive) has just been read; m is the next token."""
        def out(pred, obj, pps, time):
            if any(v[0] == 'chez' for _, v in pps if isinstance(v, tuple)):
                if any(v[0] == 'chez' and v[1] != _chez(base['subj']) for _, v in pps if isinstance(v, tuple)):
                    return                                   # "je suis chez toi" is not "at home"
                pps = tuple((r, HOME if isinstance(v, tuple) and v[0] == 'chez' else v) for r, v in pps)
            yield dict(base, pred=pred, tense=tense, modal=modal, obj=obj, pps=pps, time=time)

        t, n = self.t, self.n
        impf = tense == 'IMPF'
        if impf:
            tense = 'PAST'
        for key, (verb, phrases) in DAT.items():             # rendre visite à Ana, envoyer un SMS à Ana
            phrase = phrases[base['neg']]
            if lemma != verb or tuple(t[m:m + len(phrase)]) != phrase:
                continue
            k = m + len(phrase)
            if clit:
                pro = {'D3P': '3P', 'DIT': 'IT'}.get(clit, clit)
                if clit in ('3P', 'IT') or key in L.DATIVE_ANIMATE and pro == 'IT':
                    return                                   # "les", "le" are direct objects
                tl = self.tail(k, key)
                if tl:
                    yield from out(('v', key), ('pro', pro), *tl)
            else:
                v = self.value(k, 'a')
                tl = v and (key not in L.DATIVE_ANIMATE or _animate_value(v[0])) and self.tail(v[1], key)
                if tl:
                    yield from out(('v', key), v[0], *tl)
            return
        if clit in DAT_CLIT.values():
            return
        for key, (verb, phrases) in NOOBJ.items():           # écrire un SMS
            phrase = phrases[base['neg']]
            if lemma == verb and tuple(t[m:m + len(phrase)]) == phrase:
                tl = None if clit else self.tail(m + len(phrase), key)
                if tl:
                    yield from out(('v', key), None, *tl)
                return
        if lemma == 'être':
            if clit:
                return
            if modal is None:
                for q in (2, 1):
                    key = ADJ_SURF.get(tuple(t[m:m + q]))
                    tl = key and self.tail(m + q)
                    if tl:
                        yield from out(('a', key), None, *tl)
            tl = self.tail(m)
            if tl:
                yield from out(('v', 'BE_AT'), None, *tl)
            return
        if lemma == 'avoir' and self.at(m) == 'besoin':
            if not clit:
                for r in self.rest(m + 1, None, 'de'):
                    yield from out(('v', 'NEED'), *r)
            return
        idiom = IDIOM_SURF.get((lemma, self.at(m)))
        if idiom and not (lemma == 'aller' and tense == 'PAST' and not impf):
            tl = None if clit or modal else self.tail(m + 1)
            if tl:
                yield from out(('a', idiom), None, *tl)
            return
        if lemma == 'aller' and impf:
            return                                           # "j'allais au parc" is not a completed trip
        key = 'HAVE' if lemma == 'avoir' else OBJ_LEMMA.get(lemma) or LEMMA_KEY.get(lemma) or RECIP_KEY.get(lemma)
        if key is None:
            return                                           # "rendre" alone is not in the lexicon
        for r in self.rest(m, clit, 'q' if key in L.QUANT_OBJ else 'neg' if base['neg'] else 'n', key):
            if lemma in RECIP_KEY and not (r[0] is None and _agr(base['subj'])[2]):
                continue                                     # "se retrouver" only as "meet each other"
            if key in L.OBJ_VERB and (r[0] is None) != (lemma not in OBJ_LEMMA):
                continue                                     # je sais / je connais Ana
            if key in L.DATIVE_ANIMATE and r[0] is not None and _animate_value(r[0]):
                continue                                     # a person is visited with "rendre visite à"
            if key in DAT and key not in VLEM or key in NOOBJ and r[0] is None:
                continue
            yield from out(('v', key), *r)

    @staticmethod
    def reflexive(found, lemma, refl):
        """Keeps the readings whose verb is rightly written with (refl) or without a reflexive pronoun."""
        for d in found:
            obj = d['obj']
            if lemma in L.BODY_REFL and refl:            # "je me suis cassé la jambe": my leg
                if isinstance(obj, NP) and obj.head in L.BODY and obj.det == 'def' and d['subj'] in POSS:
                    yield dict(d, obj=obj._replace(det=POSS[d['subj']]))
            elif refl == _reflexive(lemma, d['subj'], obj) or not refl and lemma in L.BODY_REFL:
                yield d

    def infinitive(self, base, modal, tense, m, pi, periphrastic=False):
        for clit, k, y, refl in self.clitic(m, pi):
            verb = INF.get(self.at(k))
            if verb and not (periphrastic and verb == 'chercher'):   # "aller chercher" means to fetch
                yield from self.reflexive(self.there(self.main(base, verb, tense, modal, clit, k + 1), y, verb),
                                          verb, refl)

    def clause(self, i, act):
        """Subject-first clause from i to the end. Yields Clause field dicts."""
        t, n = self.t, self.n
        for subj, pi, j in self.subjects(i):
            ne = self.at(j) == 'ne'
            j += ne
            for clit, k, y, refl in self.clitic(j, pi):
                for lemma, tense in FIN.get(self.at(k), {}).get(pi, ()):
                    m = k + 1
                    neg = self.at(m) == 'pas'
                    m += neg
                    if ne and not neg:
                        continue
                    base = dict(act=act, subj=subj, neg=neg)
                    if lemma in MODAL_LEMMA or lemma == 'aller' or tense == 'COND':
                        if clit is None and not y and not refl and tense in ('PRES', 'COND'):
                            if tense == 'COND':
                                yield from self.infinitive(base, 'SHOULD', 'PRES', m, pi)
                            elif lemma == 'aller':           # "je vais venir" = futur
                                yield from self.infinitive(base, None, 'FUT', m, pi, periphrastic=True)
                            else:
                                yield from self.infinitive(base, MODAL_LEMMA[lemma], 'PRES', m, pi)
                        if lemma in ('pouvoir', 'devoir'):
                            continue
                    if tense == 'PRES' and lemma in ('avoir', 'être') and self.at(m) in PART:
                        verb = PART[t[m]]
                        aux = 'E' if refl and verb in FLEX else LEM[verb]['aux']
                        if verb not in STATIVE and aux == ('A' if lemma == 'avoir' else 'E'):
                            yield from self.reflexive(
                                self.there(self.main(base, verb, 'PAST', None, clit, m + 1), y, verb), verb, refl)
                    yield from self.reflexive(self.there(self.main(base, lemma, tense, None, clit, m), y, lemma),
                                              lemma, refl)

    def request(self, lets=False):
        """tu imperative (R), or with lets the nous imperative (LETS): "Mangeons.", "Ne l'appelons pas."."""
        t = self.t
        ne = t[0] == 'ne'
        pi = 3 if lets else 1
        base = dict(act='LETS', subj='1P') if lets else dict(act='R', subj='2S')
        own = 'nous' if lets else 'toi'                  # the reflexive pronoun after the verb
        for clit, k, y, refl in (self.clitic(1, pi) if ne else [(None, 0, False, False)]):
            w = self.at(k)
            if lets:
                lemma = FIN.get(w, {}).get(3, [(None, None)])[0]
                lemma = lemma[0] if lemma[1] == 'PRES' else None
            else:
                lemma = IMP.get(w)
            if y or not lemma:
                continue
            m = k + 1
            neg = self.at(m) == 'pas'
            m += neg
            if ne and not neg:
                continue
            options = [(clit, m)]
            table = LETS_CLIT if lets else IMP_CLIT
            if not ne and not neg and self.at(m) in table:           # attends-moi, prends-le
                options.append((table[t[m]], m + 1))
            for cl, m2 in options:
                if ne:
                    variants = [(refl, m2)]
                else:                                                # repose-toi, reposons-nous
                    variants = [(False, m2)] if lemma not in REFL else []
                    if (lemma in REFL or lemma in FLEX) and not neg and self.at(m2) == own:
                        variants.append((True, m2 + 1))
                for r, m3 in variants:
                    yield from self.reflexive(self.main(dict(base, neg=neg), lemma, 'PRES', None, cl, m3), lemma, r)

    def without(self, drop):
        keep = [i for i in range(self.n) if i not in drop]
        return _P([self.t[i] for i in keep], [self.o[i] for i in keep])

    def stylistic(self, act):
        """"Où est José ?": question word, verb, then a noun or name subject."""
        s = self.value(2)
        if s and self.t[1] in FIN:
            e = s[1]
            p = _P(self.t[2:e] + [self.t[1]] + self.t[e:], self.o[2:e] + [None] + self.o[e:])
            yield from p.clause(0, act)

    def question(self, inverted):
        t = self.t
        need = None                                      # for WHAT: must the verb be "avoir besoin"?
        if t[:3] == ['est', 'ce', 'que']:
            found = self.clause(3, 'Q')
        elif t[:2] == ['est', 'ce']:                     # "est-ce prêt ?"
            found = _P(['ce', 'est'] + t[2:], [None, None] + self.o[2:]).clause(0, 'Q')
        elif t[0] in ('où', 'quand'):
            act = 'WHERE' if t[0] == 'où' else 'WHEN'
            if t[1:4] == ['est', 'ce', 'que']:
                found = self.clause(4, act)
            else:
                found = list(self.clause(1, act)) + ([] if inverted else list(self.stylistic(act)))
        elif t[0] == 'que':
            need = False
            if t[1:4] == ['est', 'ce', 'que']:
                found = self.clause(4, 'WHAT')
            else:
                found = self.clause(1, 'WHAT') if inverted else self.stylistic('WHAT')
        elif t[:2] == ['de', 'quoi']:
            need = True
            found = self.clause(5 if t[2:5] == ['est', 'ce', 'que'] else 2, 'WHAT')
        else:
            wh = [i for i, w in enumerate(t) if w in ('où', 'quand', 'quoi')]
            if not wh:
                found = self.clause(0, 'Q')
            elif len(wh) == 1 and wh[0] > 0:             # "tu es où ?", "tu veux quoi ?"
                i = wh[0]
                if t[i] == 'quoi':
                    need = t[i - 1] == 'de'
                    found = self.without({i, i - 1} if need else {i}).clause(0, 'WHAT')
                else:
                    found = self.without({i}).clause(0, 'WHERE' if t[i] == 'où' else 'WHEN')
            else:
                found = []
        for d in found:
            if need is None or (d['pred'] == ('v', 'NEED')) == need:
                yield d


def parse(body, term):
    low, orig, inverted = _norm(body, term) or ([], [], False)
    if not low:
        return None
    for toks, name in ((low, ()), (low[:-1], (orig[-1],))):     # "Merci." and "Merci Ana."
        key = INTJ_SURF.get(tuple(toks))
        if key and (not name or _P(low, orig).name(len(low) - 1)):
            return ('intj', key) + name if (term == '?') == (key in INTJ_Q) else None

    polite = False
    for i in range(len(low) - 3):
        if low[i:i + 4] == POLITE:
            del low[i:i + 4], orig[i:i + 4]
            polite = True
            break
    conn = None
    if low[:2] == ['parce', 'que'] and len(low) > 2:
        conn, low, orig = 'BECAUSE', low[2:], orig[2:]
    elif low and low[0] in CONJ and len(low) > 1:
        conn, low, orig = CONJ[low[0]], low[1:], orig[1:]
    frame = None
    for length in (4, 3):                                # "je pense que", "je suis sûr que"
        if tuple(low[:length]) in FRAME_SURF and len(low) > length and term != '?':
            frame, low, orig = FRAME_SURF[tuple(low[:length])], low[length:], orig[length:]
            break
    advs, keep = [], []
    i = 0
    while i < len(low):
        for length in range(ADV_MAXLEN, 0, -1):
            key = ADV_SURF.get(tuple(low[i:i + length]))
            if key == 'INSTEAD' and i + length < len(low) and low[i + length] in ('de', 'du', 'des'):
                return None                              # "à la place de Milo" is "instead of Milo"
            if key:
                advs.append(key)
                i += length
                break
        else:
            keep.append(i)
            i += 1
    if len(set(advs)) != len(advs) or len(advs) > 2 or not keep:
        return None
    p = _P([low[i] for i in keep], [orig[i] for i in keep])
    advs = tuple(sorted(advs, key=RANK['adv'].get))

    def read(p):
        if term == '?':
            return list(p.question(inverted))
        if frame:
            return list(p.clause(0, 'S'))
        return list(p.clause(0, 'S')) + list(p.request()) + list(p.request(lets=True))

    found = read(p)
    front = p.time_at(0)                                 # "Demain je travaille."
    if front and front[1] < p.n:
        found += [dict(d, time=front[0]) for d in read(_P(p.t[front[1]:], p.o[front[1]:])) if d['time'] is None]
    readings = set()
    for d in found:
        if polite and d['act'] != 'R':
            continue
        try:
            readings.add(validate(Clause(**d, advs=advs, conn=conn, polite=polite, frame=frame)))
        except ValueError:
            pass
    return readings.pop() if len(readings) == 1 else None


# Words that are never names; see guards.py.
from .guards import STOP as _STOP  # noqa: E402
KNOWN.update(_STOP[LANG])
