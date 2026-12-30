"""Print a side-by-side review sheet: every concept and grammar pattern in English, Spanish and French.

    python -X utf8 a3_review.py > proposals/004-translation-review-sheet.md

Reviewers check each row: do the three sentences mean the same thing, and is each one correct?
"""
from a3 import codec
from a3.concepts import VERBS, NOUNS, ADJS, ADVS, TIMES, INTJS, NO_REQUEST, MOTION
from a3.model import Clause, NP, validate

LANGS = ('en', 'es', 'fr')
rows = []


def add(section, label, item):
    try:
        validate(item)
    except ValueError:
        return
    rows.append((section, label, [codec.lang(l).render(item) for l in LANGS]))


for v in VERBS:
    pred = ('v', v)
    if v == 'BE_AT':
        add('Verbs', v, Clause('S', pred, 'PAST', pps=(('LOC', NP('PARK')),)))
        add('Verbs', v, Clause('Q', pred, 'PRES', subj='2S', pps=(('LOC', 'HERE'),)))
        continue
    obj = None if v in MOTION or v in ('STAY', 'WAIT', 'SLEEP', 'WORK', 'ARRIVE', 'LEAVE') else NP('MAP')
    obj = {'MEET': ('name', 'Ana'), 'CALL': ('pro', '2S'), 'HELP': ('pro', '1S'), 'FEED': NP('DOG'), 'PICK_UP': NP('KID', 'def', 1),
           'EAT': NP('BREAD', 'bare'), 'DRINK': NP('WATER', 'bare'), 'COOK': NP('DINNER'), 'WASH': NP('CAR'), 'DRIVE': NP('TRUCK'),
           'OPEN': NP('DOOR'), 'CLOSE': NP('GATE'), 'CHARGE': NP('PHONE'), 'CANCEL': NP('TRIP'), 'PAY': NP('TICKET', 'def', 1),
           'START': NP('HIKE'), 'FINISH': NP('HIKE'), 'WAIT': ('pro', '1S'), 'BRING': NP('ROPE'), 'TAKE': NP('JACKET', 'indef'),
           'CARRY': NP('TENT'), 'SEND': NP('PHOTO', 'def', 1)}.get(v, obj)
    add('Verbs', v, Clause('S', pred, 'PAST', obj=obj))
    add('Verbs', v, Clause('S', pred, 'FUT', neg=True, subj='3SF', obj=obj))
    if v not in NO_REQUEST:
        add('Verbs', v, Clause('R', pred, subj='2S', obj=obj))
    else:
        add('Verbs', v, Clause('Q', pred, 'PRES', subj='2S', obj=obj))
for n in NOUNS:
    add('Nouns', n, Clause('S', ('v', 'SEE'), 'PRES', obj=NP(n, 'def')))
    add('Nouns', n, Clause('S', ('v', 'HAVE'), 'PRES', subj='1P', obj=NP(n, 'bare', 2)))
    add('Nouns', n, Clause('S', ('v', 'BE_AT'), 'PRES', subj='3SM', pps=(('NEAR', NP(n, 'my')),)))
for a in ADJS:
    add('Adjectives', a, Clause('S', ('a', a), 'PRES', subj='1S'))
    add('Adjectives', a, Clause('S', ('a', a), 'PAST', neg=True, subj=NP('DOOR', 'def', 1)))
    add('Adjectives', a, Clause('S', ('v', 'NEED'), 'PRES', obj=NP('BAG', 'indef', 0, a)))
for a in ADVS:
    add('Adverbs', a, Clause('S', ('v', 'WAIT'), 'PRES', subj='1P', advs=(a,)))
for t in TIMES:
    add('Times', t, Clause('S', ('v', 'ARRIVE'), 'FUT', subj='3P', time=('t', t)))
for i in INTJS:
    add('Stock phrases', i, ('intj', i))

go = ('v', 'GO')
G = 'Grammar'
for p in ('1S', '2S', '3SM', '3SF', 'IT', '1P', '2P', '3P'):
    add(G, 'subject ' + p, Clause('S', ('v', 'HAVE'), 'PRES', subj=p, obj=NP('KEY', 'def', 1)))
    add(G, 'subject ' + p + ' past, to home', Clause('S', go, 'PAST', subj=p, pps=(('LOC', NP('HOME')),)))
for p in ('1S', '2S', 'IT', '1P', '2P', '3P'):
    add(G, 'object ' + p, Clause('S', ('v', 'SEE'), 'PAST', subj='3SF' if p != '2S' else '1S', obj=('pro', p)))
    add(G, 'request with object ' + p, Clause('R', ('v', 'CALL'), subj='2S', obj=('pro', p)) if p != '2S'
        else Clause('R', ('v', 'CALL'), subj='2S', neg=True, obj=('pro', '1S')))
    add(G, 'with ' + p, Clause('S', ('v', 'COME'), 'FUT', subj='3SM', pps=(('WITH', ('pro', p)),)))
for m in ('CAN', 'MUST', 'WANT', 'SHOULD'):
    add(G, 'modal ' + m, Clause('S', ('v', 'LEAVE'), 'PRES', modal=m, time=('t', 'TOMORROW')))
    add(G, 'modal ' + m + ' question', Clause('Q', ('v', 'BRING'), 'PRES', modal=m, subj='2S', obj=NP('FOOD', 'bare')))
    if m != 'MUST':
        add(G, 'modal ' + m + ' negative', Clause('S', ('v', 'COME'), 'PRES', neg=True, modal=m, subj='1P'))
for act, pred, kw in [('WHERE', ('v', 'BE_AT'), dict(subj=NP('DOG'))), ('WHERE', go, dict(tense='PAST', subj='3P')),
                      ('WHEN', ('v', 'LEAVE'), dict(tense='FUT', subj='1P')), ('WHEN', ('v', 'ARRIVE'), dict(tense='PAST', subj=('name', 'Ana'))),
                      ('WHAT', ('v', 'NEED'), dict(subj='2S')), ('WHAT', ('v', 'BUY'), dict(tense='PAST', subj='3SF')),
                      ('Q', ('a', 'OPEN'), dict(subj=NP('STORE'))), ('Q', ('v', 'FIND'), dict(tense='PAST', subj='2S', obj=NP('LEASH'))),
                      ('R', ('a', 'READY'), dict(subj='2S', time=('at', 7, 0, 'N'))), ('R', ('a', 'LATE'), dict(subj='2S', neg=True)),
                      ('R', ('v', 'WAIT'), dict(subj='2S', polite=True, pps=(('LOC', 'THERE'),)))]:
    add(G, 'act ' + act, Clause(act, pred, **kw))
for d in ('def', 'indef', 'bare', 'my', 'your', 'our', 'this'):
    add(G, 'determiner ' + d, Clause('S', ('v', 'USE'), 'PRES', obj=NP('BOTTLE', d)))
    add(G, 'determiner ' + d + ' plural', Clause('S', ('v', 'USE'), 'PRES', obj=NP('BOTTLE', d, 1)))
for rel, val in [('LOC', NP('STATION')), ('IN', NP('CAR')), ('NEAR', NP('RIVER')), ('FROM', NP('AIRPORT')), ('WITH', ('name', 'Milo'))]:
    add(G, 'relation ' + rel + ' (position verb)', Clause('S', ('v', 'WAIT'), 'PRES', pps=((rel, val),)))
    add(G, 'relation ' + rel + ' (motion verb)', Clause('S', ('v', 'WALK'), 'PAST', subj='1P', pps=((rel, val),)))
for t in [('in', 1, 'MIN'), ('in', 15, 'MIN'), ('in', 2, 'HOUR'), ('for', 1, 'HOUR'), ('for', 3, 'DAY'), ('in', 1, 'WEEK'),
          ('at', 7, 0, 'N'), ('at', 7, 30, 'N'), ('at', 7, 0, 'AM'), ('at', 7, 30, 'PM'), ('at', 12, 0, 'AM'), ('at', 12, 0, 'PM'),
          ('at', 9, 15, 'PM')]:
    add(G, 'time ' + ' '.join(map(str, t)), Clause('S', ('v', 'CALL'), 'FUT', obj=('pro', '2S'), time=t))
for v, obj in (('EAT', None), ('CALL', ('pro', '3P')), ('BOOK', NP('TABLE', 'indef'))):
    add(G, "let's", Clause('LETS', ('v', v), subj='1P', obj=obj))
    add(G, "let's not", Clause('LETS', ('v', v), subj='1P', neg=True, obj=obj))
for f in ('THINK', 'HOPE', 'KNOW', 'SURE'):
    add(G, 'stance ' + f + ' present', Clause('S', ('a', 'READY'), 'PRES', subj='1P', frame=f))
    add(G, 'stance ' + f + ' past', Clause('S', ('v', 'ARRIVE'), 'PAST', subj='3SF', frame=f, time=('t', 'YESTERDAY')))
    add(G, 'stance ' + f + ' future', Clause('S', ('v', 'COME'), 'FUT', subj=('name', 'Ana'), frame=f))
    add(G, 'stance ' + f + ' negative', Clause('S', ('v', 'HAVE'), 'PRES', neg=True, subj='2S', obj=NP('KEY', 'def', 1), frame=f))
    add(G, 'stance ' + f + ' after but', Clause('S', ('a', 'LATE'), 'PRES', subj='3P', frame=f, conn='BUT'))
for i in ('THANKS', 'HELLO', 'HOW_ARE_YOU', 'HAPPY_BIRTHDAY', 'SORRY'):
    add(G, 'addressed phrase', ('intj', i, 'Ana'))
for c in ('AND', 'BUT', 'SO', 'BECAUSE', 'THEN', 'OR', 'IF'):
    add(G, 'connector ' + c, Clause('S', ('a', 'TIRED'), 'PRES', subj='1P', conn=c))

print('# 004 • Translation review sheet for A3\n')
print('Generated by `a3_review.py` from the current lexicon and renderers. Each row is one meaning rendered in three languages.')
print('Sentences are stiff on purpose in places, because each meaning has exactly one fixed rendering.')
print('Check each row for: **different meaning** between languages, **ungrammatical** wording, or wording a native speaker would **misread**.')
print('Merely unnatural wording is lower priority. Report by section and row number.\n')
section = None
for sec, label, texts in rows:
    if sec != section:
        section, n = sec, 0
        print(f'\n## {sec}\n\n| # | Concept | English | Spanish | French |\n|---|---|---|---|---|')
    n += 1
    print(f'| {n} | {label} | ' + ' | '.join(texts) + ' |')
