"""Try wordings against the meaning code: python -I -X utf8 diagnostics/try.py "I will call you at 6." ...

Prints, for each English sentence, whether it is sent as meaning, and if so how each language shows it."""
import sys
sys.path.insert(0, '.')
from a3 import codec, wire

for text in sys.argv[1:]:
    items = codec.analyze(text, 'en')
    if codec.coverage(items)[1]:
        print('LITERAL |', text)
    else:
        print('MEANING %d bytes | en: %s | es: %s | fr: %s' % (len(wire.encode(items, codec.models())),
              codec.render(items, 'en'), codec.render(items, 'es'), codec.render(items, 'fr')))
