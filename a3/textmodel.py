"""Literal text coder: a per-language character model driving an arithmetic coder.

Text that A3 cannot send as meaning is sent as characters. Each character costs about as many bits
as it is surprising, given the few characters before it, according to counts taken from the shipped
training text in a3/corpus/. Both devices hold the same training text, so nothing but the coded bits
travels. The model is static: it never learns from messages, so a lost message cannot desynchronise it.

Model: prediction by partial matching, orders ORDER..0, escape estimate D, with exclusion. A character
never seen in training is sent through a final uniform table, or as a raw code point.

Word contexts (languages in WORD_GAIN): before the character contexts, the model consults everything typed
since the start of the previous word, then since the start of the current word, with capitals folded.
Coding a known word letter by letter through these costs what coding it as one symbol after the previous
word would, and an unknown word falls through to the character contexts. Only contexts that save at least
WORD_GAIN bits over the training text are kept. Measured in proposals/008.
The stream ends with an end-of-text symbol, so no length field is needed.
"""
import functools
import pathlib

ORDER = 4                              # characters of context, unless ORDERS names the language
# English is trained on far more text (see corpus/SOURCES.md). A shorter context keeps its device
# table near the size of the others; measured in proposals/007. With word contexts, two is better: proposals/008.
ORDERS = {'en': 2}
WORD_GAIN = {'en': 16}                 # bits a word context must save over the training text to be kept
WORD_MAX = 24                          # longest word context, in characters
START, EOF = '\x02', '\x03'
BITS = 32
TOP, HALF, Q1, Q3 = (1 << BITS) - 1, 1 << (BITS - 1), 1 << (BITS - 2), 3 << (BITS - 2)
CORPUS = pathlib.Path(__file__).parent / 'corpus'


class Encoder:
    def __init__(self, w):
        self.w, self.low, self.high, self.pending = w, 0, TOP, 0

    def _emit(self, bit):
        self.w.flag(bit)
        while self.pending:
            self.w.flag(not bit)
            self.pending -= 1

    def code(self, lo, hi, total):
        span = self.high - self.low + 1
        self.high = self.low + span * hi // total - 1
        self.low = self.low + span * lo // total
        while True:
            if self.high < HALF:
                self._emit(False)
            elif self.low >= HALF:
                self._emit(True)
                self.low -= HALF; self.high -= HALF
            elif self.low >= Q1 and self.high < Q3:
                self.pending += 1
                self.low -= Q1; self.high -= Q1
            else:
                break
            self.low *= 2
            self.high = self.high * 2 + 1

    def finish(self):
        self.pending += 1
        self._emit(self.low >= Q1)


class Decoder:
    def __init__(self, r):
        self.r, self.low, self.high, self.value = r, 0, TOP, r.get(BITS)

    def target(self, total):
        return ((self.value - self.low + 1) * total - 1) // (self.high - self.low + 1)

    def code(self, lo, hi, total):
        span = self.high - self.low + 1
        self.high = self.low + span * hi // total - 1
        self.low = self.low + span * lo // total
        while True:
            if self.high < HALF:
                pass
            elif self.low >= HALF:
                self.low -= HALF; self.high -= HALF; self.value -= HALF
            elif self.low >= Q1 and self.high < Q3:
                self.low -= Q1; self.high -= Q1; self.value -= Q1
            else:
                break
            self.low *= 2
            self.high = self.high * 2 + 1
            self.value = self.value * 2 + self.r.get(1)

    def finish(self):
        self.r.pos -= BITS - 2          # the encoder wrote two closing bits; the rest was read ahead


class Model:
    def __init__(self, lines, alphabet, order=None, gain=0):
        self.order = ORDER if order is None else order
        seen = {ch for line in lines for ch in line}
        # Word characters and capital folding come from the training text alone, so a device needs no
        # Unicode tables: any character the training text lacks is simply not part of a word.
        self.wordchars = {ch for ch in seen if ch.isalpha()} | {"'", '\u2019'} if gain else set()
        self.fold = {ch: ch.lower() for ch in self.wordchars if ch.lower() != ch and ch.lower() in seen}
        counts, words = {}, {}
        for line in lines:
            s = START * self.order + line + EOF
            folded, starts = self._fold(s), []
            for i in range(self.order, len(s)):
                for k in range(self.order + 1):
                    d = counts.setdefault(s[i - k:i], {})
                    d[s[i]] = d.get(s[i], 0) + 1
                if gain:
                    for key in self._word_keys(folded, i, starts):
                        d = words.setdefault(key, {})
                        d[s[i]] = d.get(s[i], 0) + 1
                    if s[i] in self.wordchars and s[i - 1] not in self.wordchars:
                        starts.append(i)
        self.ctx = {c: sorted(d.items()) for c, d in counts.items()}
        self.wctx = {c: sorted(d.items()) for c, d in words.items() if sum(d.values()) > 1}
        if gain:
            self._prune(64 * gain)
        self.alphabet = sorted(set(alphabet) | {EOF})

    def _word_keys(self, s, i, starts):
        """Word contexts for position i of folded text s, longest first. starts: where words begin before i."""
        out = []
        for n in (2, 1):
            if len(starts) >= n:
                key = s[starts[-n]:i]
            elif len(starts) == n - 1:
                key = START + s[self.order:i]               # the message starts here
            else:
                continue
            if self.order < len(key) <= WORD_MAX:
                out.append(key)
        return out

    def _fold(self, s):
        return ''.join(self.fold.get(ch, ch) for ch in s) if self.fold else s

    def _prune(self, need):
        """Drop word contexts that save fewer than need/64 bits over the training text, shortest first.

        Integer arithmetic only, so every machine keeps the same contexts. The saving compares a context's
        own estimate with the context that would be consulted next without it.
        """
        logs = {}

        def log2(n):                                         # in units of 1/64 bit, rounded down
            if n not in logs:
                logs[n] = (n ** 64).bit_length() - 1
            return logs[n]

        tails = {}                                           # folded character context -> merged counts
        for key, table in self.ctx.items():
            if len(key) == self.order:
                d = tails.setdefault(self._fold(key), {})
                for ch, c in table:
                    d[ch] = d.get(ch, 0) + c
        for key in sorted(self.wctx, key=lambda k: (len(k), k)):
            body = key.lstrip(START)
            starts = [i for i in range(1, len(body)) if body[i] in self.wordchars and body[i - 1] not in self.wordchars]
            if key[0] == START and body and body[0] in self.wordchars:
                starts.insert(0, 0)
            back = self.wctx.get(body[starts[-1]:]) if starts and len(body) - starts[-1] > self.order else None
            back = dict(back or tails.get(key[len(key) - self.order:], {}))
            total, n, saved = sum(back.values()) or 1, sum(c for _, c in self.wctx[key]), 0
            for ch, c in self.wctx[key]:
                num, den = (2 * back[ch] - 1, 2 * total) if ch in back else (len(back) or 1, 80 * total)
                saved += c * (log2(2 * c - 1) - log2(2 * n) - log2(num) + log2(den))
            if saved < need:
                del self.wctx[key]

    def wcontext(self, key):
        """Sorted (character, count) pairs seen after this word context, or nothing."""
        return self.wctx.get(key, ())

    def context(self, key):
        """Sorted (character, count) pairs seen after this context, or nothing."""
        return self.ctx.get(key, ())

    def _contexts(self, hist):
        """Count tables to consult for the text so far, longest context first."""
        if self.wordchars:
            w = self.wordchars
            starts = [i for i in range(self.order, len(hist)) if hist[i] in w and hist[i - 1] not in w]
            for key in self._word_keys(self._fold(hist), len(hist), starts):
                yield self.wcontext(key)
        for k in range(self.order, -1, -1):
            yield self.context(hist[len(hist) - k:])

    def _tables(self, hist):
        """Yield (symbols, weights) from the longest matching context down; then the uniform table."""
        seen = set()
        for table in self._contexts(hist):
            if not table:
                continue
            live = [(s, c) for s, c in table if s not in seen]
            if live:
                yield [s for s, _ in live], [2 * c - 1 for _, c in live] + [len(live)]
                seen.update(s for s, _ in live)
        rest = [s for s in self.alphabet if s not in seen]
        yield rest, [1] * (len(rest) + 1)                   # its escape: a raw code point follows

    def encode(self, text, w):
        if START in text or EOF in text:
            raise ValueError('control character')
        enc, hist = Encoder(w), START * self.order
        for ch in text + EOF:
            for syms, weights in self._tables(hist):
                i = syms.index(ch) if ch in syms else len(syms)
                lo = sum(weights[:i])
                enc.code(lo, lo + weights[i], sum(weights))
                if i < len(syms):
                    break
            else:
                for shift in (14, 7, 0):
                    enc.code((ord(ch) >> shift) & 127, ((ord(ch) >> shift) & 127) + 1, 128)
            hist += ch
        enc.finish()

    def decode(self, r, limit=4096):
        dec, hist, out = Decoder(r), START * self.order, []
        while True:
            for syms, weights in self._tables(hist):
                t, lo, i = dec.target(sum(weights)), 0, 0
                while lo + weights[i] <= t:
                    lo += weights[i]; i += 1
                dec.code(lo, lo + weights[i], sum(weights))
                if i < len(syms):
                    ch = syms[i]
                    break
            else:
                cp = 0
                for _ in range(3):
                    t = dec.target(128)
                    dec.code(t, t + 1, 128)
                    cp = (cp << 7) | t
                if cp > 0x10FFFF or 0xD800 <= cp < 0xE000 or chr(cp) in self.alphabet or chr(cp) == START:
                    raise ValueError('literal code point')
                ch = chr(cp)
            if ch == EOF:
                dec.finish()
                return ''.join(out)
            out.append(ch)
            if len(out) > limit:
                raise ValueError('literal too long')
            hist += ch


def _lines(lang):
    out = []
    for path in sorted(CORPUS.glob(lang + '_*.txt')):
        out += [l for l in path.read_text(encoding='utf8').replace('\r', '').split('\n') if l]
    return out


@functools.lru_cache(None)
def models(langs):
    """{lang: Model} for the languages that have training text. The last-resort alphabet is shared."""
    text = {lang: _lines(lang) for lang in langs}
    alphabet = {chr(c) for c in range(32, 127)} | {ch for ls in text.values() for l in ls for ch in l}
    return {lang: Model(ls, alphabet, ORDERS.get(lang, ORDER), WORD_GAIN.get(lang, 0)) for lang, ls in text.items() if ls}
