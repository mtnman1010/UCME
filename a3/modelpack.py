"""Compact read-only form of a text model, for devices with little memory.

    python -m a3.modelpack OUT_DIR      # writes OUT_DIR/textmodel_<lang>.bin for each language

textmodel.Model builds Python dictionaries from the training text. A microcontroller cannot do that:
it has a few megabytes of flash and a few hundred kilobytes of RAM. pack() writes the same counts as
one flat byte string that can sit in flash and be searched in place. Packed reads that byte string
directly, without building any table in memory, and produces exactly the same bits as the Model it
came from. It is the reference for a C decoder.

Layout, all integers little-endian:
  'UCTM', version u8, order u8
  symbols: count u16, then that many u32 code points, ascending. A character's index is its id.
  alphabet: count u16, then u32 code points, ascending. The last-resort table of textmodel.
  for each order k = 0..order:
    contexts u32, entry bytes u32
    index: one u32 per 64 contexts, the entry offset where that block of contexts starts
    keys: contexts * k bytes, each key is k symbol ids, keys ascending
    sizes: contexts bytes, the number of entries of each context
    entries: for each context in key order, its (symbol id u8, count) pairs, ids ascending.
             count is one byte below 255, else 255 followed by u24.
"""
import struct
import sys
from .textmodel import Model, models

MAGIC, VERSION, BLOCK = b'UCTM', 1, 64


def pack(model):
    symbols = sorted({ch for key in model.ctx for ch in key} | {ch for t in model.ctx.values() for ch, _ in t})
    if len(symbols) > 255:
        raise ValueError('too many symbols for one-byte ids')
    sid = {ch: i for i, ch in enumerate(symbols)}
    ORDER = model.order
    out = [MAGIC, bytes([VERSION, ORDER]), struct.pack('<H', len(symbols))]
    out += [struct.pack('<I', ord(ch)) for ch in symbols]
    out.append(struct.pack('<H', len(model.alphabet)))
    out += [struct.pack('<I', ord(ch)) for ch in model.alphabet]
    for k in range(ORDER + 1):
        keys = sorted(bytes(sid[ch] for ch in key) for key in model.ctx if len(key) == k)
        back = {bytes(sid[ch] for ch in key): key for key in model.ctx if len(key) == k}
        index, sizes, entries = [], bytearray(), bytearray()
        for n, key in enumerate(keys):
            if n % BLOCK == 0:
                index.append(struct.pack('<I', len(entries)))
            table = model.ctx[back[key]]
            sizes.append(len(table))
            for ch, count in table:
                entries.append(sid[ch])
                entries += bytes([count]) if count < 255 else b'\xff' + count.to_bytes(3, 'little')
        out += [struct.pack('<II', len(keys), len(entries)), b''.join(index), b''.join(keys), bytes(sizes),
                bytes(entries)]
    return b''.join(out)


class Packed(Model):
    """A text model read in place from pack() output. Same interface and same bits as Model."""

    def __init__(self, data):
        self.data = data = memoryview(data)
        if bytes(data[:4]) != MAGIC or data[4] != VERSION:
            raise ValueError('not a text model of this version')
        self.order = ORDER = data[5]
        pos = 6
        n, = struct.unpack_from('<H', data, pos); pos += 2
        self.symbols = [chr(c) for c in struct.unpack_from(f'<{n}I', data, pos)]; pos += 4 * n
        self.sid = {ch: i for i, ch in enumerate(self.symbols)}
        n, = struct.unpack_from('<H', data, pos); pos += 2
        self.alphabet = [chr(c) for c in struct.unpack_from(f'<{n}I', data, pos)]; pos += 4 * n
        self.orders = []                      # per order: (contexts, index, keys, sizes, entries) offsets
        for k in range(ORDER + 1):
            count, size = struct.unpack_from('<II', data, pos); pos += 8
            index = pos; pos += 4 * ((count + BLOCK - 1) // BLOCK)
            keys = pos; pos += count * k
            sizes = pos; pos += count
            self.orders.append((count, index, keys, sizes, pos)); pos += size
        if pos != len(data):
            raise ValueError('text model length')

    def context(self, key):
        try:
            want = bytes(self.sid[ch] for ch in key)
        except KeyError:
            return ()
        k, data = len(key), self.data
        count, index, keys, sizes, entries = self.orders[k]
        lo, hi = 0, count
        while lo < hi:                        # binary search over the fixed-width keys
            mid = (lo + hi) // 2
            if bytes(data[keys + mid * k:keys + mid * k + k]) < want:
                lo = mid + 1
            else:
                hi = mid
        if lo == count or bytes(data[keys + lo * k:keys + lo * k + k]) != want:
            return ()
        pos = entries + struct.unpack_from('<I', data, index + 4 * (lo // BLOCK))[0]
        skip = sum(data[sizes + lo - lo % BLOCK:sizes + lo])
        out = []
        for n in range(skip + data[sizes + lo]):
            sym, c = data[pos], data[pos + 1]
            pos += 2
            if c == 255:
                c = int.from_bytes(data[pos:pos + 3], 'little'); pos += 3
            if n >= skip:
                out.append((self.symbols[sym], c))
        return out


if __name__ == '__main__':
    import pathlib
    from . import codec
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for lang, model in codec.models().items():
        blob = pack(model)
        (out / f'textmodel_{lang}.bin').write_bytes(blob)
        print(lang, len(blob), 'bytes')
