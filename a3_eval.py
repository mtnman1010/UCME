"""Score A3 against A2 and a shared-dictionary deflate on parallel text. Prints aggregates only.

    python a3_eval.py challenge.tsv [private/blind.tsv ...] [--misses]
    python a3_eval.py private/messages.txt --lang en     # plain text, one message per line
    python a3_eval.py private/thread.txt --lang en --thread   # the file is one conversation, in order

--misses also prints the segments A3 sent as literal text. Do not use it on a held-out set.
"""
import csv
import re
import sys
import zlib

import ucme
from a3 import codec, wire
from a3.model import Clause


def a2_dict(lang):
    text = ' '.join(v[lang] for v in ucme.R.values())
    return re.sub(r'\{\w+\}', '', text).encode('utf8')


def deflate_baseline(raw, lang):
    c = zlib.compressobj(9, zlib.DEFLATED, -15, zdict=a2_dict(lang))
    return min(len(c.compress(raw) + c.flush()), len(raw)) + 2


def score(path, langs, misses, thread=False):
    with open(path, encoding='utf-8-sig', newline='') as f:
        if path.lower().endswith('.tsv'):
            rows = list(csv.DictReader(f, delimiter='\t'))
        else:
            rows = [{langs[0]: line.strip()} for line in f.read().splitlines() if line.strip()]
    print(f'\n{path}: {len(rows)} rows')
    print('lang  utf8   A2      deflate+dict  A3      A3 ratio  full  part  none  sentences meaning/literal')
    packets = {}
    for lang in langs:
        sender, receiver = (codec.Conversation(), codec.Conversation()) if thread else (None, None)
        u = a2 = dz = a3 = sem = lit = 0
        full = part = none = 0
        for n, row in enumerate(rows):
            text = row[lang]
            raw = text.encode('utf8')
            items = codec.analyze(text, lang)
            if thread:
                packet = sender.pack(text, lang)
                back = receiver.unpack(packet, lang)
            else:
                packet = wire.encode(items, codec.models())
                back = codec.unpack(packet, lang)
            if back != codec.render(items, lang):
                raise AssertionError((path, n, lang))
            s, l = codec.coverage(items)
            sem += s; lit += l
            if l == 0:
                full += 1
                packets.setdefault(n, {})[lang] = packet
            elif s:
                part += 1
            else:
                none += 1
            if misses:
                for i in items:
                    if i[0] == 'lit':
                        print('   miss', lang, n + 1, repr(i[2]))
            u += len(raw); a2 += len(ucme.pack(text, lang)); dz += deflate_baseline(raw, lang); a3 += len(packet)
        print(f'{lang}    {u:<6} {a2:<7} {dz:<13} {a3:<7} {u / a3:<9.2f} {full:<5} {part:<5} {none:<5} {sem}/{lit}')
    if len(langs) > 1:
        both = [p for p in packets.values() if len(p) == len(langs)]
        same = sum(1 for p in both if len(set(p.values())) == 1)
        print(f'rows fully encoded as meaning in all of {",".join(langs)}: {len(both)}; identical packets: {same}; '
              f'different: {len(both) - same}')


if __name__ == '__main__':
    argv = sys.argv[1:]
    only = [argv.pop(argv.index('--lang') + 1)] if '--lang' in argv else None
    for path in [a for a in argv if not a.startswith('--')]:
        if not path.lower().endswith('.tsv') and not only:
            sys.exit('plain text needs --lang en|es|fr')
        score(path, only or codec.available(), '--misses' in argv, '--thread' in argv)
