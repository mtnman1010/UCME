"""Word-and-character predictor experiment for the literal text coder.

    python -X utf8 experiments/word_contexts.py [dev|all] ["words=2,minc=2,gain=16,order=2" ...]

The model before this change predicted each character from the few characters before it. This adds contexts that
start at a word boundary: everything typed since the start of the current word, and since the start of
the word before it. They are consulted before the character contexts, with the same escape rule.
Coding a word letter by letter through these contexts costs the same bits as coding it as one symbol
given the previous word, and an unknown word simply falls through to the character contexts.

dev scores the development files only; all adds the held-out files, totals only. Results: proposals/008.
"""
import sys, time; sys.path.insert(0, '.')
from a3 import textmodel as T, wire


def is_word(ch):
    return ch.isalpha() or ch in "'\u2019"


def word_keys(s, i, starts, order, words, maxlen, fold):
    """Word-aligned contexts for position i, longest first. starts: word-start positions up to i."""
    out = []
    for n in range(words, 0, -1):
        if len(starts) >= n:
            key = s[starts[-n]:i]
        elif len(starts) == n - 1:
            key = T.START + s[order:i]
        else:
            continue
        if order < len(key) <= maxlen:
            out.append(key.lower() if fold else key)
    return out


class WordModel(T.Model):
    def __init__(self, lines, alphabet, order, words=2, minc=2, maxlen=24, fold=True, gain=0):
        super().__init__(lines, alphabet, order)
        self.words, self.maxlen, self.fold = words, maxlen, fold
        counts = {}
        for line in lines:
            s = T.START * order + line + T.EOF
            starts = []
            for i in range(order, len(s)):
                for key in word_keys(s, i, starts, order, words, maxlen, fold):
                    d = counts.setdefault(key, {})
                    d[s[i]] = d.get(s[i], 0) + 1
                if is_word(s[i]) and not is_word(s[i - 1]):
                    starts.append(i)
        self.wctx = {k: sorted(d.items()) for k, d in counts.items() if sum(d.values()) >= minc}
        if gain:
            self._prune(gain)

    def _fallback(self, key):
        """The table that would be consulted next if this context were absent."""
        body = key.lstrip(T.START)
        starts = [i for i in range(1, len(body)) if is_word(body[i]) and not is_word(body[i - 1])]
        if key[0] == T.START and is_word(body[0]):
            starts.insert(0, 0)
        if starts and len(body) - starts[-1] > self.order and body[starts[-1]:] in self.wctx:
            return self.wctx[body[starts[-1]:]]
        return None

    def _prune(self, gain):
        """Drop contexts that save fewer than `gain` bits over the training text, shortest first."""
        import math
        tails = {}                                       # folded last characters -> merged character counts
        for k, t in self.ctx.items():
            if len(k) == self.order:
                d = tails.setdefault(k.lower(), {})
                for ch, c in t:
                    d[ch] = d.get(ch, 0) + c
        for key in sorted(self.wctx, key=len):
            table = self.wctx[key]
            back = self._fallback(key) or sorted(tails.get(key[-self.order:], {}).items())
            bn, bd = sum(c for _, c in back), dict(back)
            n, saved = sum(c for _, c in table), 0.0
            for ch, c in table:
                pb = (2 * bd[ch] - 1) / (2 * bn) if ch in bd else (len(back) or 1) / (2 * (bn or 1)) / 40
                saved += c * (math.log2((2 * c - 1) / (2 * n)) - math.log2(pb))
            if saved < gain:
                del self.wctx[key]

    def _contexts(self, hist):
        starts = [i for i in range(self.order, len(hist)) if is_word(hist[i]) and not is_word(hist[i - 1])]
        for key in word_keys(hist, len(hist), starts, self.order, self.words, self.maxlen, self.fold):
            yield self.wctx.get(key, ())
        yield from super()._contexts(hist)

    def size(self):
        """Rough device bytes for the word contexts: key, one length byte, one size byte, two per entry."""
        return sum(len(k.encode()) + 2 + 2 * len(t) for k, t in self.wctx.items())


def load(f):
    return [l for l in open(f, encoding='utf8').read().splitlines() if l]


def tsv(f, col):
    return [l.split('\t')[col] for l in load(f)[1:]]


def bits(m, texts):
    n = 0
    for t in texts:
        w = wire.W(); m.encode(t, w); n += len(w.bits)
    return n


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'dev'
    sets = {'en': {'real3 dev': load('private/real_en_3_dev.txt'), 'blind1': tsv('private/blind.tsv', 0)},
            'es': {'blind1': tsv('private/blind.tsv', 1)}, 'fr': {'blind1': tsv('private/blind.tsv', 2)}}
    if mode == 'all':
        sets['en']['real all'] = sum((load(f'private/real_en_{n}_nourl.txt') for n in (1, 2, 3)), [])
        for i, lang in enumerate(('en', 'es', 'fr')):
            sets[lang]['blind2'] = tsv('private/blind2.tsv', i)
            sets[lang]['round7'] = tsv('diagnostics/round7.tsv', i + 1)
    base = T.models(('en', 'es', 'fr'))
    configs = [dict(words=w, minc=c, fold=f) for w in (1, 2) for c in (2, 3, 5) for f in (True,)]
    if len(sys.argv) > 2:
        configs = [eval('dict(%s)' % a) for a in sys.argv[2:]]
    for lang, data in sets.items():
        lines, order = T._lines(lang), {'en': 3}.get(lang, T.ORDER)   # the model before this change
        plain = T.Model(lines, base[lang].alphabet, order)
        names = list(data)
        print(lang, 'order', order, ' '.join('%s %d chars' % (n, sum(map(len, data[n]))) for n in names))
        ref = {n: bits(plain, data[n]) for n in names}
        print('  %-44s' % 'characters only', ' '.join('%s %6d B' % (n, (ref[n] + 7) // 8) for n in names))
        for cfg in configs:
            t0 = time.time()
            m = WordModel(lines, base[lang].alphabet, cfg.pop('order', order), **cfg)
            row = ' '.join('%s %+5.1f%%' % (n, 100 * (bits(m, data[n]) / ref[n] - 1)) for n in names)
            print('  %-44s' % str(cfg), row, ' +%d KB, %d contexts (%.0fs)' % (m.size() // 1024, len(m.wctx), time.time() - t0), flush=True)
