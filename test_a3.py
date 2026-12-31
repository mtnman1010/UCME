"""A3 tests. Run: python test_a3.py [en es fr] [--n 20000]. No dependencies."""
import random
import sys

from a3 import codec, guards, wire
from a3.examples import ENGLISH
from a3.model import Clause, NP, random_item


def split(sentence):
    s = sentence.strip()
    return s.rstrip('.?!').rstrip(), '?' if s.endswith('?') else '.'


def test_wire():
    for bad in ['', '00', 'ff', '40', '0000', '3f', 'c0']:
        try:
            wire.decode(bytes.fromhex(bad))
        except ValueError:
            continue
        raise AssertionError('accepted malformed packet ' + bad)
    rng = random.Random(7)
    for _ in range(3000):
        items = tuple(random_item(rng) for _ in range(rng.randint(1, 4)))
        packet = wire.encode(items)
        assert wire.decode(packet) == items
        try:
            wire.decode(packet + b'\x00')
        except ValueError:
            pass
        else:
            raise AssertionError('accepted trailing byte')
    lit = (('lit', 'fr', 'Ça marche, à plus ! 🐕'), ('emoji', '👍'))
    assert wire.decode(wire.encode(lit)) == lit
    test_text_model()
    test_tables()
    if set(codes) >= {'en', 'es', 'fr'}:
        test_safety()
    print('wire: round trip and malformed-packet checks passed')


def test_safety():
    """Regression cases from ChatGPT's round 6 review (proposal 005). Each was a silent change of meaning."""
    def meaning(text, lang='en'):
        return codec.coverage(codec.analyze(text, lang))[1] == 0
    # 1. "only" attaches to different things; no clause containing it may be sent as meaning.
    for text in ('Only I need water.', 'I need only water.', 'I only need water.'):
        assert not meaning(text), text
    # 2. A capitalized name must not be read as a common word.
    assert not meaning('I will call Bill.')
    assert not meaning('Bill called me.') and not meaning('Bill is late.')
    assert meaning('Mom called me.') and meaning('Dinner is ready.')
    assert meaning('I will pay the bill.') and meaning('I will call Ana.')
    assert codec.unpack(codec.pack('I will call Ana.', 'en'), 'es') == 'Llamaré a Ana.'
    # 3. A state of a living thing is refused on an object.
    assert not meaning('I need a sick bag.')
    assert meaning('The dog is sick.') and meaning('My leg is hurt.')
    # 4. A message is all meaning or all literal, so a condition is never stranded.
    for lang in ('en', 'es', 'fr'):
        text = 'I need help. Unless I text you first.'
        assert codec.unpack(codec.pack(text, 'en'), lang) == text
    # 5. A packet that lost its tail must fail, not decode as something else.
    ms = codec.models()
    for text in ('I am not safe.', 'I am safe.', 'Where are you?', 'I will arrive in 30 minutes.', 'zzz qqq'):
        packet = codec.pack(text, 'en')
        for cut in range(max(0, len(packet) - 7), len(packet)):
            try:
                wire.decode(packet[:cut], ms)
            except ValueError:
                continue
            raise AssertionError(f'cut packet decoded: {text!r} at {cut} of {len(packet)} bytes')
        for pad in (b'\x80', b'\x01\x01', b'\x00\x01'):
            try:
                wire.decode(packet + pad, ms)
            except ValueError:
                continue
            raise AssertionError(f'padded packet decoded: {text!r}')
    # Same-language delivery may send the smaller of meaning and text, and never a larger packet.
    for text in ('Tomás will come to dinner.', 'Where are you?', 'I am at home.', 'zzz qqq'):
        small, full = codec.pack(text, 'en', translate=False), codec.pack(text, 'en')
        assert len(small) <= len(full) and codec.unpack(small, 'en') in (text, codec.unpack(full, 'en'))
    print('safety: scope, name, living-state, stranded-condition and cut-packet cases all refused')


def test_tables():
    from a3 import tables
    recorded = tables.RECORD.read_text(encoding='ascii').strip()
    assert tables.fingerprint() == recorded, (
        'The shared tables changed, so packets no longer mean the same thing to older devices. '
        'If that is intended, run "python -m a3.tables --write" and say so in the change.')
    print('tables: fingerprint matches the recorded one for wire version', wire.VERSION)


def test_text_model():
    from a3 import textmodel
    lines = ['See you at 7.', 'on my way', 'Ça marche, à plus !', '¿Dónde estás?', 'ok 👍']
    models = {'en': textmodel.Model(lines, set(''.join(lines)))}
    models.update(codec.models())
    rng = random.Random(7)
    chars = 'abcdefghij eèñ¿?!.,:\'’0123456789ABC👍🐕\u4e2d\U0001F9ED\t'
    for n in range(3000):
        lang = rng.choice(sorted(models))
        text = rng.choice(lines) if n % 3 == 0 else ''.join(rng.choice(chars) for _ in range(rng.randint(1, 90)))
        items = (('lit', lang, text), ('emoji', '👍'), ('lit', lang, text[::-1]))[:rng.randint(1, 3)]
        packet = wire.encode(items, models)
        assert wire.decode(packet, models) == items, (lang, text)
        assert len(packet) <= len(wire.encode(items)), 'model made a literal bigger than raw'
    from a3 import modelpack                    # the compact device form must give exactly the same bits
    for lang, model in codec.models().items():
        packed = {lang: modelpack.Packed(modelpack.pack(model))}
        for n in range(300):
            text = rng.choice(textmodel._lines(lang)) if n % 2 else ''.join(rng.choice(chars) for _ in range(40))
            packet = wire.encode((('lit', lang, text),), {lang: model})
            assert wire.encode((('lit', lang, text),), packed) == packet, (lang, text)
            assert wire.decode(packet, packed) == (('lit', lang, text),)
    for n in range(3000):                       # garbage must fail cleanly or decode, never hang or crash
        junk = bytes([rng.randrange(192, 256)] + [rng.randrange(256) for _ in range(rng.randint(0, 30))])
        try:
            wire.decode(junk, models)
        except ValueError:
            pass


def test_language(code, n):
    mod = codec.lang(code)
    rng = random.Random(42)
    for i in range(n):
        item = random_item(rng)
        text = mod.render(item)
        back = mod.parse(*split(text))
        if back != item:
            raise AssertionError(f'{code} round trip #{i}\n  text  {text!r}\n  sent  {item}\n  got   {back}')
    print(f'{code}: {n} random meanings rendered and parsed back identically')


def test_examples(codes):
    en = codec.lang('en')
    meanings = [en.parse(*split(s)) for s in ENGLISH]
    for i, (s, m) in enumerate(zip(ENGLISH, meanings)):
        assert m is not None and en.render(m) == s, (i, s, m and en.render(m))
    for code in codes:
        if code == 'en':
            continue
        table = __import__('a3.examples_' + code, fromlist=['EXAMPLES']).EXAMPLES
        assert sorted(table) == list(range(len(ENGLISH))), code + ': examples must cover every row'
        mod = codec.lang(code)
        for i, variants in table.items():
            for v in variants:
                got = mod.parse(*split(v))
                if got != meanings[i]:
                    raise AssertionError(f'{code} example {i} {v!r}\n  want {meanings[i]}\n  got  {got}')
    print('examples:', len(ENGLISH), 'shared meanings agree across', ', '.join(codes))


def test_codec(codes):
    rng = random.Random(3)
    for _ in range(300):
        items = tuple(random_item(rng) for _ in range(rng.randint(1, 3)))
        packet = wire.encode(items)
        for src in codes:
            text = codec.render(items, src)
            if guards.blocked(src, text) or any(guards.implausible(src, i) for i in items):
                assert any(i[0] == 'lit' for i in codec.analyze(text, src)), (src, text)   # refused, not guessed
                continue
            assert codec.pack(text, src) == packet, (src, text)
            for dst in codes:
                assert codec.unpack(packet, dst) == codec.render(items, dst)
    for text in ['Yes!', 'zzz qqq', 'I am at home 🏠', 'Totally unknown words here. I am at home.', 'OK']:
        for code in codes:
            got = codec.unpack(codec.pack(text, code), code)
            assert got, text
    en = 'en'
    assert codec.pack('I am at home.', en) != codec.pack('I am not at home.', en)
    assert codec.pack('Are you at home?', en) != codec.pack('I am at home.', en)
    assert codec.unpack(codec.pack('zzz qqq.', en), en) == 'zzz qqq.'
    # Guards: a sentence-initial common word is not a name; an ambiguous word is not guessed.
    for code, text in [('en', 'Who has the map?'), ('en', 'Someone has the keys.'), ('es', '¿Quién tiene el mapa?'),
                       ('es', 'Yo llevo la tienda.'), ('es', '¿Cuándo compra el pan?'), ('es', 'Compró el pan.'), ('fr', 'Qui a la carte ?'), ('fr', "Je l'ai retrouvé."), ('fr', 'Je suis à la maison.'),
                       ('fr', 'Je vais au café.')]:
        if code in codes:
            assert all(i[0] == 'lit' for i in codec.analyze(text, code)), (code, text)
    print('codec: every language packs its rendering to the same bytes; literals survive')


if __name__ == '__main__':
    args = sys.argv[1:]
    n = int(args[args.index('--n') + 1]) if '--n' in args else 20000
    codes = [a for a in args if a in ('en', 'es', 'fr')] or codec.available()
    test_wire()
    for code in codes:
        test_language(code, n)
    test_examples(codes)
    test_codec(codes)
    if set(codes) >= {'en', 'es', 'fr'}:
        import a3_presets
        rows = a3_presets.presets()
        for packet, texts in rows:              # typing what a preset displays must send the same packet
            for lang, text in zip(a3_presets.LANGS, texts):
                assert codec.pack(text, lang) == packet, (lang, text)
        print('presets:', len(rows), 'preset messages encode as meaning, render in en, es, fr and re-enter identically')
    print('all A3 tests passed for', ', '.join(codes))
