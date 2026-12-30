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
    'en': None,
    # "tienda" is store or tent; only "tienda de campaña" is clear.
    'es': re.compile(r"\btiendas?\b(?! de campaña)"),
    # "retrouver" with a thing as object means "find again", not "meet". "au café" is the place,
    # which this lexicon calls "bistrot". "toujours" is "still" or "always".
    'fr': re.compile(r"\b(?:l['’]|le |la |les )(?:ai |as |a |avons |avez |ont )?(?:pas )?retrouv|"
                     r"\b(?:au|aux|dans le|dans un|dans les) cafés?\b|\btoujours\b"),
}


def blocked(code, text):
    pattern = AMBIGUOUS[code]
    return bool(pattern and pattern.search(text.lower()))
