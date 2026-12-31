"""Safety guards shared by the language modules. Both exist to prevent a wrong meaning.

STOP: common words that must never be taken for a proper name when they start a sentence
("Who has the map?" is not about a person called Who).

AMBIGUOUS: surface patterns whose other everyday sense is a different concept. A sentence that
matches is sent as literal text. Receivers still see these words in renderings; senders in that
language cannot use them until the parser can tell the senses apart.
"""
import re

STOP = {
    'en': """who whom whose which what when where why how someone somebody anyone anybody everyone
        everybody nobody noone something anything everything nothing none both each either neither
        all any some many much few several most more less other another such same that those there
        if while although though since until unless before after during about against between
        just really actually well oh hey hi yeah nope never always often sometimes usually
        let lets get got gets give gave tell told say said says think thought know knew make made
        put keep kept turn hope guess looks seems sounds mine yours ours theirs his her their its
        he she they them him today tonight tomorrow yesterday sorry thanks please ok okay yes no""",
    'es': """quién quien quiénes alguien nadie todos todas todo toda nada algo alguno alguna algunos
        algunas ninguno ninguna cada ambos otro otra otros otras mucho mucha muchos muchas poco poca
        pocos pocas varios varias más menos tal mismo misma qué que cuál cuáles cuándo cuando dónde
        donde cómo como por porque si aunque mientras desde hasta antes después durante sobre entre
        contra sin según hola oye bueno pues ya también tampoco siempre nunca jamás quizá quizás
        acaso ojalá claro vale gracias perdón sí no él ella ellos ellas usted ustedes eso esto
        aquello ese esa esos esas aquel aquella hay había hubo dice dijo creo creía pienso sé""",
    'fr': """qui quelqu'un quelqu personne tout tous toute toutes rien quelque quelques chose chacun
        chacune aucun aucune plusieurs autre autres même mêmes tel telle beaucoup peu trop assez
        plus moins que quoi quel quelle quels quelles quand où comment pourquoi si parce puisque
        lorsque pendant depuis jusque avant après durant entre contre sans selon salut coucou bon
        ben alors donc aussi jamais toujours souvent parfois peut-être bien sûr merci pardon oui
        non on il elle ils elles lui leur eux ça cela ceci ce cet cette ces celui celle voilà voici
        dit pense crois croyais sais faut""",
}
STOP = {k: set(v.split()) for k, v in STOP.items()}

AMBIGUOUS = {
    # "only" changes meaning with what it attaches to (only I / only water); the model has no field for
    # that, so a clause with it is never sent as meaning.
    'en': re.compile(r"\bonly\b"),
    # "tienda" is store or tent; only "tienda de campaña" is clear.
    # Round 3: "vamos a ..." is usually "let's". "te quiero" is "I love you", not "I want you". "como" is
    # mostly "like/as", not "I eat". "para" is mostly "for", not "stop". "hijos" is children, not only sons.
    # "aún no / todavía no" is "not yet".
    'es': re.compile(r"\btiendas?\b(?! de campaña)|\bvamos\b|\b(?:te|os|lo|la|los|las) quier\w+\b(?! mucho)|\bcomo\b"
                     r"|\bpara\b|\bhijos\b|\b(?:aún|todavía) no\b(?=\s*\S)"
                     # Round 6: "sigo aquí" is "I am still here", not FOLLOW. "a un oso" after a verb is an object
                     # with a stray personal "a", not a destination. "solo" before a verb is usually "only", not ALONE.
                     r"|\b(?:sigo|sigues|sigue|seguimos|siguen) (?:aquí|allí|ahí|en|sin)\b|\ba una? (?:oso|serpiente|animal)\b"
                     r"|\bsol[oa]s? (?!en\b|con\b)\w"
                     # "only" changes meaning with what it attaches to (only I / only water); the model
                     # has no field for that, so a clause with it is never sent as meaning.
                     r"|\bsolamente\b|\bsólo\b"),
    # "au café" is the place, which this lexicon calls "bistrot". "toujours" is "still" or "always".
    # "à la maison" is the everyday "at home", but "maison" here is HOUSE and HOME is "chez moi".
    # Round 3: "courses" is shopping, not races. "la femme" and "la fille" are a woman and a girl, not WIFE
    # and DAUGHTER. "aimer" is like or love. "monter" is usually going up, not RIDE. "il s'est passé" is
    # impersonal, not "he". "ça va bien" is "I am fine", not "it is fine".
    'fr': re.compile(r"\b(?:au|aux|dans le|dans un|dans les) cafés?\b|\btoujours\b|\bà la maison\b"
                     r"|\bcourses\b|\b(?:la|une|les|des|cette) (?:femmes?|filles?)\b|\baim\w+\b|\bmont(?:e|es|ons|ez|ent|é|er|era\w*)\b"
                     r"|\bil (?:s'est passé|se passe)\b|\bça va (?:bien|mal|mieux)\b|\bseulement\b"),
}


def blocked(code, text):
    pattern = AMBIGUOUS[code]
    return bool(pattern and pattern.search(text.lower()))


ANIMATE = {'DOG', 'CAT', 'FRIEND', 'MOM', 'DAD', 'KID', 'BROTHER', 'SISTER', 'NEIGHBOR', 'BOSS', 'DOCTOR',
           'GUIDE', 'GROUP', 'VET'}
NO_OBJECT_VERBS = {'BE_AT', 'ARRIVE', 'LEAVE', 'GO', 'COME', 'RETURN', 'STAY', 'SLEEP', 'WORK', 'WALK'}


LIVING = {'DOG', 'CAT', 'FRIEND', 'MOM', 'DAD', 'KID', 'BROTHER', 'SISTER', 'NEIGHBOR', 'BOSS', 'DOCTOR', 'GUIDE',
          'GROUP', 'VET', 'FAMILY', 'WIFE', 'HUSBAND', 'PARENT', 'SON', 'DAUGHTER', 'BABY', 'PERSON', 'TEAM',
          'POLICE', 'RESCUE_TEAM', 'ANIMAL', 'BEAR', 'SNAKE'}
LIVING_STATES = {'TIRED', 'SICK', 'HUNGRY', 'THIRSTY', 'EXCITED', 'WORRIED', 'HAPPY', 'HURT', 'ALONE', 'SURE'}
BARE_SUBJECTS = {'MOM', 'DAD', 'WATER', 'FOOD', 'LUNCH', 'DINNER', 'BREAKFAST', 'COFFEE', 'MILK', 'BREAD', 'ICE',
                 'MONEY', 'GAS', 'WORK', 'TRAFFIC', 'MUSIC', 'HELP', 'POWER', 'SMOKE', 'RAIN', 'SNOW', 'WIND',
                 'MEDICINE', 'BEER', 'WINE'}
BODY = {'LEG', 'ARM', 'HEAD', 'FOOT', 'HAND'}


def _walk(x):
    yield x
    if isinstance(x, tuple):
        for y in x:
            yield from _walk(y)


def implausible(code, item):
    """Spanish "¿Cuándo compra el pan?" means "when does he/she buy the bread", but with the subject
    dropped it parses as "when does the bread buy". Refuse a where/when question whose subject is a
    thing, has no object, and whose verb normally takes one: the thing is probably the object."""
    from .model import Clause, NP
    # "a sick bag" is a bag for a sick person, not an ill bag. A state only a living thing can be in is
    # refused on anything else, apart from an injured body part.
    if isinstance(item, Clause):
        nps = [x for x in _walk(item) if isinstance(x, NP)]
        if any(n.adj in LIVING_STATES and n.head not in LIVING and not (n.adj == 'HURT' and n.head in BODY)
               for n in nps):
            return True
        # "Bill called me." must not become "bill (the invoice) called me". A subject with no article is
        # accepted only for family words and things that are normally said without one.
        if (isinstance(item.subj, NP) and item.subj.det == 'bare' and item.subj.num == 0
                and item.subj.head not in BARE_SUBJECTS):
            return True
        if (item.pred[0] == 'a' and item.pred[1] in LIVING_STATES and isinstance(item.subj, NP)
                and item.subj.head not in LIVING and not (item.pred[1] == 'HURT' and item.subj.head in BODY)):
            return True
    # French "je suis" is both "I am" and "I follow". "Je suis Ana." must never be sent as "I follow Ana",
    # so a first-person present FOLLOW with an object is refused in French.
    if (code == 'fr' and isinstance(item, Clause) and item.pred == ('v', 'FOLLOW') and item.subj == '1S'
            and item.tense == 'PRES' and item.modal is None and item.act in ('S', 'Q') and item.obj is not None):
        return True
    return (code == 'es' and isinstance(item, Clause) and item.act in ('WHERE', 'WHEN')
            and item.pred[0] == 'v' and item.pred[1] not in NO_OBJECT_VERBS and item.obj is None
            and isinstance(item.subj, NP) and item.subj.head not in ANIMATE)
