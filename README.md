# Fastest Run-Length Decoder in Python 3.13

[![make.fun · u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/kaistt-ashes/fastest-rle-decoder/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/kaistt-ashes/fastest-rle-decoder/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

Decodes one run-length encoded line (`a3b2c1` → `aaabbc`) with as
little CPU time as possible: up to 100,000 letter/count pairs
decoding to up to 1,000,000 letters, counts of one to seven digits,
neighbouring pairs allowed to share a letter.

No regular expressions — loading that module costs more than the
decode itself. A sample of the line's head picks one of two paths:

- **Almost all counts single-digit:** the few multi-digit pairs are
  the only places two digits touch, so a translated mask (digits →
  `0`, the rest → space) finds them with `bytes.find` in C. The
  long single-digit stretches between them are decoded with no
  Python loop: stride slices split letters from digits,
  translations turn each into an index into a table of prebuilt
  runs, and `map()` chains add the indices and look the runs up.
  Each multi-digit pair is expanded on its own, and if exceptions
  turn out far more numerous than the sample promised, the path
  gives up and the byte loop redoes the line.
- **Otherwise:** one Python loop over the bytes builds each count
  digit by digit and extends a `bytearray` with a prebuilt run
  (counts up to 32) or a fresh repetition for larger counts.

Tables are built only in the branch that needs them, and the input
is read at exactly its file size rather than into a megabyte
buffer. Locally (Python 3.12, throttled CPU, decode only) synthetic
100,000-pair lines in the shapes the rules describe take about
8–9 ms on the segmented path and 11–18 ms on the byte loop,
against about 18–20 ms for a plain byte loop and 20–31 ms for a
translate-and-split decoder on the same lines; the public practice
line decodes in about 11 ms and the full-size line in about 9 ms.

## Run

The grader passes each test as the only file in the input directory
(`MAKEFUN_INPUT_DIR`, default `/input`) and expects the answer in
the output directory (`MAKEFUN_OUTPUT_DIR`, default `/output`)
under the same name with a `.out` suffix:

```bash
python3 -P -s main.py
```

Python 3.13, standard library only, no network. The answer is the
exact decoded lowercase ASCII string followed by a single newline.

<sub>Entered on [make.fun](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8).</sub>
