"""Fingerprint of everything a receiver needs to hold for one wire version.

    python -m a3.tables            # print the fingerprint
    python -m a3.tables --write    # record it in a3/tables.sha256 after a deliberate change

Two devices can only talk if these match (D-007): the concept lists, the field tables of the meaning
model, and the text-model training text. Language lexicons are not included. They decide how a
meaning is worded on one device, not what the bits mean.
"""
import hashlib
import pathlib
import sys
from . import concepts, model, textmodel, wire

RECORD = pathlib.Path(__file__).parent / 'tables.sha256'


def fingerprint():
    h = hashlib.sha256()

    def add(*parts):
        for part in parts:
            h.update(repr(part).encode('utf8') + b'\n')

    add(wire.VERSION, textmodel.ORDER, sorted(textmodel.ORDERS.items()), sorted(textmodel.WORD_GAIN.items()),
        textmodel.WORD_MAX)
    add(*(concepts.TABLES[name] for name in sorted(concepts.TABLES)))
    add(sorted(concepts.MOTION), sorted(concepts.NO_REQUEST))
    add(model.LANGS, model.ACTS, model.TENSES, model.MODALS, model.CONNS, model.FRAMES, model.PERSONS,
        model.OBJ_PERSONS, model.DETS, model.RELS, model.UNITS, model.PERIODS)
    for lang in model.LANGS:
        add(textmodel._lines(lang))
    return h.hexdigest()


if __name__ == '__main__':
    if '--write' in sys.argv:
        RECORD.write_text(fingerprint() + '\n', encoding='ascii')
    print(fingerprint())
