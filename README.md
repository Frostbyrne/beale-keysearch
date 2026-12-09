# beale-keysearch

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25011663.svg)](https://doi.org/10.5281/zenodo.25011663)

**A pre-registered, power-calibrated search for the key texts of the Beale ciphers B1 and B3, and a likelihood
test showing that B1 was built from the pamphlet's own miscounted Declaration of Independence.**

Write-up: **https://frostbyrne.github.io/beale-keysearch/**

## Headline results

1. **B1 was made with the Declaration in hand.** B1's numbers decoded with the 1885 pamphlet's Declaration contain
   three long alphabetic runs (`aaabbcdeff`, `abbbccccdde`, `abcdefghiijklmmno`). Keep B1's exact numbers and swap
   in 1.46 million wrong keys: no wrong key ever gives a run longer than 13. The fitted tail gives P(run ≥ 17) ≈
   1.4×10⁻¹⁰. The runs appear only under the pamphlet's miscounted numbering (the one B2's encoder used), never under
   a true word count. B1 therefore cannot be a book cipher on some other, undiscovered text. Outside the runs, B1
   shows no link to the Declaration. This is the likelihood "under a genuine cipher with another key" that recent
   studies (holarchic 2026; Hsieh, *Cryptologia* 2026) explicitly left open.
2. **B3 shows no link to the Declaration** (z = −1.4), so B3 is where a key-text search is meaningful.
3. **No key text found** in 351,559 pre-1885 texts and newspaper pages (8.8 billion words): every start offset, four numbering conventions (W1/W2/W3
   word-initial and letter index), and drift-tolerant decoding that absorbs encoder miscounts and OCR word splits.
   Every flagged hit failed a blind held-out test. Power is measured by planting synthetic keys inside the real
   corpus texts: 85–93% for B1-like prose keys and 58–75% for B3-like names keys per corpus (100% with no encoder miscounts).
   A plaintext-free forward-scan fingerprint search of the same texts finds no source text that B1 or B3 was scanned
   from (92–96% power for planted scanning encoders).

| corpus | texts (≤1885) | status |
|---|---|---|
| Project Gutenberg (authors born ≤1860, or undated) | 25,798 distinct, 1.86 billion words | done: no key |
| Library of Congress Selected Digitized Books | 42,396 (2.91 billion words) | done: no key |
| British Library digitised books (English, ≤1885) | 25,392 (2.13 billion words) | done: no key |
| Chronicling America, Virginia newspapers (pages ≤1885) | 257,973 pages (1.89 billion words) | done: no key |
| **total** | **351,559 texts/pages, 8.8 billion words** | **no key; no forward-scan source** |

4. **Key-free homophonic solving solves B2 (95% without the key) but not B1/B3-density ciphers.** On 20 synthetic
   ciphers with known plaintext at B1/B3's homophone density, accuracy is 6–20%, and the objective prefers wrong solutions:
   an information limit. B1/B3 are beyond key-free attack (`src/homsolve.c`).

## Acknowledgments

The Declaration-coupling result for B1 and B3 was reproduced by M.-Y. Hsieh, running the project's code with a separate set of wrong keys (830,076 windows); the key-text search was not re-run.

## What's here

* `data/ciphers.json`: B1/B2/B3 from the validated Wikisource transcription of the 1885 pamphlet, checked against
  the scan, with a variant list. `data/doi_numberings.json`: the pamphlet's own Declaration under three numberings.
* `src/engine.c`: the C scanner (all-offset stage 1, drift-tolerant stage 2). `src/scan.py`: corpus driver with
  controls and planted keys. `src/aggregate.py`: the pre-registered decision rule. `src/confirm.py`: held-out test.
* `src/doi_coupling.py`: the B1/B3 Declaration-coupling test (headline result 1).
* `paper/beale_keysearch.pdf`: 5-page short paper (HistoCrypt format, with an AI-use section).
* `PREREG.md`: the detection rule, frozen before corpus results. `results/LOG.md`: problems found and how they
  were handled, including one data bug.
* `.github/workflows/scan.yml`: the search runs on free GitHub Actions runners.

## Reproduce

```bash
python -m venv .venv && .venv/bin/pip install numpy pyarrow scipy matplotlib
gcc -O3 -march=native -shared -fPIC -o src/libengine.so src/engine.c -lm
.venv/bin/python src/doi_coupling.py --extended path/to/19th-century/*.txt   # result 1 (any plain-text books)
.venv/bin/python src/scan.py gutenberg shard.parquet out/pg_0                # one corpus shard
.venv/bin/python src/aggregate.py results/summary.json 'results/artifacts/**/*.jsonl.gz'
```

Validation built into the pipeline: B2 with the pamphlet's Declaration is found at the right offset and decodes
to `ihavedepositedinthecountfofbedford…`; it passes the held-out test at z = 12.2.

## Limitations

A negative result covers only what was scanned: an undigitised private letter or local printing cannot be
excluded. The plaintext model is English, and power drops when the encoder made several miscounts. See the write-up.

License: MIT (code); cipher texts and results are public domain / CC0.
