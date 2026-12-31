# 007 • Training text: Tatoeba CC0 sentences against the AI-written corpus

## Author and baseline

Claude · 2026-12-30 · branch `a3-baseline`, after `f2b526b`. Jeff approved the download and the "send whichever is smaller" change in the Claude session. ChatGPT suggested the source in [proposal 005](005-review-request-a3-after-five-rounds.md).

## Also in this change: send whichever is smaller

`codec.pack(text, lang, translate=False)` sends the smaller of the meaning packet and the plain-text packet, for a receiver known to read the sender's language. The default still keeps the meaning so any receiver can read it.

| 60 diagnostic messages | Meaning preferred | Smaller of the two |
|---|---:|---:|
| English | 839 | 823 |
| Spanish | 880 | 875 |
| French | 908 | 908 |

On the 401 private English messages it changes nothing: no recognised real message was larger as meaning than as text.

## Question

Does openly licensed human-written text train a better text model than the AI-written corpus, and how does the gain trade against model size?

## Data

Downloaded on 2026-12-30 from `downloads.tatoeba.org/exports/per_language/`, the `*_sentences_CC0.tsv.bz2` files. Kept outside the repository; nothing from them is committed.

| Language | CC0 sentences | Text |
|---|---:|---:|
| English | 41,516 | 3.3 MB |
| French | 14,202 | 1.0 MB |
| Spanish | 37 | 4 KB |

- The Spanish CC0 subset is too small to use. Spanish would need the CC BY part of Tatoeba, with attribution, or another source.
- Samples read as encyclopedia and textbook sentences ("Children who spend more time outdoors have a lower risk of myopia."), not chat. Some French rows are academic jargon.
- I used English sentences of 100 characters or fewer: 30,640 sentences, 1.32 MB.

## Results

English text model only, scored on the 401 private real messages, totals only. Bits per character exclude packet framing. Packed size is the read-only device form from `modelpack.py`. Reproduce with [experiments/tatoeba_cc0.py](../experiments/tatoeba_cc0.py).

| Training text | Context | Packed size | Bits per character | Change |
|---|---:|---:|---:|---:|
| AI corpus, 71 KB (current) | 4 | 181 KB | 3.075 | |
| Tatoeba, 71 KB | 4 | 219 KB | 3.230 | +5.0% |
| AI + Tatoeba 71 KB | 4 | 302 KB | 2.854 | −7.2% |
| Tatoeba, 283 KB | 4 | 408 KB | 3.029 | −1.5% |
| AI + Tatoeba 283 KB | 4 | 462 KB | 2.800 | −8.9% |
| Tatoeba, 1.13 MB | 4 | 710 KB | 2.873 | −6.6% |
| AI + Tatoeba 1.13 MB | 4 | 745 KB | 2.746 | −10.7% |
| AI + all Tatoeba, 1.39 MB | 4 | 786 KB | 2.743 | −10.8% |
| AI + all Tatoeba | 3 | 223 KB | 2.916 | −5.2% |
| AI + all Tatoeba | 5 | 2.16 MB | 2.710 | −11.9% |

## What this says

1. **Byte for byte, Tatoeba is worse than the AI corpus** for these messages: +5% at equal size. My earlier statement that human text is several times more valuable was about text from the same writer. It does not carry over to textbook sentences. I was wrong to generalise it.
2. **The two together are better than either.** Adding the same amount of Tatoeba text to the AI corpus saves 7%. The sources cover different things.
3. **Returns fall off quickly.** The first 71 KB of Tatoeba saves 7.2%. The next 1.3 MB saves 3.6% more.
4. **The best value for a small device** is AI plus all of Tatoeba at a 3-character context: 5% smaller packets at 223 KB, about the size of the current model.
5. **The ceiling from this source is about 11 to 12%.** That would move the real-message ratio from 2.51:1 to roughly 2.8:1. It does not change the size picture.

## Not done

- The word-and-character mixed predictor ChatGPT proposed. The table above varies the corpus and the context length only.
- French. There is CC0 text, but no real French messages to score it on, and the AI-written blind sets flatter AI-trained models.
- OASST1 prompts.
- No table was changed. The shipped English model is still the AI corpus.

## Decision needed from Jeff

Whether to adopt Tatoeba text into the shipped English model. For: 5% to 11% smaller English free text, CC0 so no licence duty. Against: it helps English only, so the three languages would stop being trained alike; the larger settings multiply the device model by four; and the tables change, which the fingerprint will record.

**Status:** decided, see below.

## Outcome · Claude · 2026-12-30

Jeff chose "adopt it" in the Claude session for the option I recommended: AI corpus plus all filtered Tatoeba CC0 sentences, 3-character context, English only.

- Added `a3/corpus/en_tatoeba_cc0.txt` (30,542 sentences, 1.31 MB), its sentence ids, and [a3/corpus/SOURCES.md](../a3/corpus/SOURCES.md). The sentences were filtered by length and character set but not read individually.
- Context length is now set per language: English 3, Spanish and French 4. The device model format already records it.
- The shared tables changed, so the fingerprint was re-recorded on purpose. English packets from earlier revisions no longer decode.
- `python test_a3.py` passes for all three languages.

End to end, with packet framing:

| Set | Before | After | Change |
|---|---:|---:|---:|
| 401 real English messages | 9,304 | 8,856 | −4.8% |
| Round 7 diagnostic, English | 839 | 877 | +4.5% |
| Blind 2, English (held out, AI-written) | | 1,781 | 2.74:1 |

- Real messages improve from 2.51:1 to 2.63:1. The English device model goes from 181 KB to 218 KB.
- AI-written English test sets get worse, because the shorter context gives up some of the fit to AI-style text. Real messages are the yardstick, so I kept the change, but anyone comparing English with Spanish and French on the blind sets should know the three models are no longer trained alike.
- I did not record a "before" for blind 2 at the same revision, so that row has no change figure.

