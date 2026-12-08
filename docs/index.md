---
title: "The Beale ciphers: an exhaustive calibrated key-text search, and proof that B1 was built from the Declaration"
---

# The Beale ciphers B1 and B3: what a rigorous search rules out

*A reproducible study ([5-page paper, PDF](https://github.com/Frostbyrne/beale-keysearch/releases/download/v1.0/beale_keysearch.pdf)). Code, data and every number on this page come from
[github.com/Frostbyrne/beale-keysearch](https://github.com/Frostbyrne/beale-keysearch).*

## Headline results

1. **B1's numbers were chosen with the Declaration of Independence in hand, using the same miscounted
   Declaration that B2's encoder used.** Decode B1 with that Declaration and you get three long alphabetic
   runs: `aaabbcdeff`, `abbbccccdde` and `abcdefghiijklmmno`. We kept B1's exact number sequence and replaced the
   Declaration with 1.46 million wrong keys (windows of 19th-century books). No wrong key produced a run longer
   than 13. The fitted tail puts the chance of a run ≥17 at about **1.4×10⁻¹⁰ per wrong key**. Under the true
   word count the runs disappear; they appear only under the pamphlet's miscounted numbering. So B1 cannot be
   a book cipher on some other, unknown text that merely coincides with the Declaration. Whatever B1 is, it was
   made from that particular miscounted Declaration. Outside the three runs, B1 shows no detectable link to the
   Declaration (z = 1.2), so B1 is not a Declaration book cipher either.
   This fills a gap stated explicitly in the two most recent studies (holarchic 2026; Hsieh, *Cryptologia* 2026):
   neither had a likelihood for the Gillogly strings under "genuine with another key".
2. **B3 shows no link to the Declaration** (alphabetic-increment z = −1.4 against the same wrong-key null; the best
   of 183 shifted or renumbered Declaration variants is z = 2.1, about what the maximum of that many trials should give).
   So B3 is the cipher for which a key-text search actually means something.
3. **B3 was not made by running a finger forward through the Declaration.** B3's numbers climb steadily (serial
   correlation 0.62). That pattern led the best-fitting recent hoax model (holarchic 2026) to propose that B3 was
   produced by scanning forward through the Declaration's first three pages for words with made-up initials.
   That model makes a sharp, key-specific prediction: on each short ascending step, the new word must be the
   *first* word after the previous one with that initial. Against the pamphlet's Declaration, only 34% of B3's 240
   such steps have this property, against 35% ± 3.5% for wrong keys. The best of 183 renumbered or shifted
   Declarations, even allowing ±1 counting slips, reaches 45%, matching the maximum over random windows of other
   books (46%). Against holarchic's own 1,311-word Declaration list, the list their nearest-forward encoder uses, B3 gives 35% (36% with ±1 tolerance). A forward scan would give about 95–100% (verified by simulation). B3's ascending structure came from
   something else: either a forward scan through a *different* text, or no key consultation at all.
   This test needs no plaintext model, so it can also search for that text: see the fingerprint search below.
4. **Key-text search: no key text found** in **351,559 texts and newspaper pages (8.8 billion words)** available
   before 1885:
   - 25,798 Project Gutenberg texts (1.86 billion words);
   - 42,396 Library of Congress books dated ≤1885 (2.91 billion words of OCR);
   - 25,392 British Library books dated ≤1885 (2.13 billion);
   - 257,973 Virginia newspaper pages from Chronicling America (58 titles, 1797–1885; 1.89 billion).

   Every start offset was scored under 4 numbering conventions, with drift-tolerant decoding. No non-degenerate hit
   survived the pre-registered rule, and the few non-degenerate hits flagged in the letter-index convention all failed
   the blind held-out test. On these same texts the pipeline recovers **85–93%** of planted B1-like keys and **58–75%**
   of planted B3-like keys under each corpus's own threshold (86% / 55% under a single corpus-wide threshold): 100%
   with no encoder miscounts, falling as miscounts accumulate (Figure 2).

## Why another Beale study

Book-cipher "solutions" to Beale appear every year, and most are pattern-matching on noise. Prior computational
searches (the largest: 8,594 Gutenberg texts, holarchic 2026) decoded each text from word 1, or from coarse
500-word steps, under a single numbering convention. They had no tolerance for miscounting and no calibrated
null. B2's own encoder miscounted the Declaration several times (Mateer, *Cryptologia* 2013), and OCR text adds
word splits and merges, so a rigid decoder can miss the right key even when it is in the corpus.

## Method

* **Corpora** (texts available 1820–1885): Project Gutenberg English texts by authors born ≤1860 or died ≤1885, or
  undated (40,536 texts); British Library 19th-century digitised books (English, dated ≤1885); Library of Congress
  Selected Digitized Books (≤1885); Virginia newspapers from Chronicling America (pages dated ≤1885).
* **Every start offset** in every text, under four numbering conventions: W1 (words, hyphenated compound = 1),
  W2 (hyphen-split), W3 (every whitespace token, numerals included), and L (letter index).
* **Stage 1** scores each decode with an English letter-quadgram model against the decode's *own* unigram
  distribution (a likelihood ratio, so low-entropy junk such as tables of contents doesn't score well). Scores are
  z-normalised within each text, at nested levels that use only cipher numbers ≤150/300/600/all, so a key whose
  count drifts after word T is still found from its clean prefix.
* **Stage 2** refines the top 5 offsets per text, convention and cipher with a drift-tolerant decoder: a
  cumulative step function of word-count shifts (|shift| ≤ 12) fitted greedily, with a 4-nat penalty per change.
* **Calibration**: refined scores of 6 random offsets per text give the null. Shuffled B1/B3 run through the
  identical pipeline (on 1 text in 10) and give the family-wise threshold.
* **Power**: on 1 text in 20, a synthetic cipher is planted, using that real (often OCR) text as its key, with a
  B2-like encoder (preference for low numbers, ±1–2 errors, cumulative miscounts). The planted key must be
  recovered by the identical pipeline under the frozen detection rule.
* **Detection rule and held-out confirmation** were [pre-registered](https://github.com/Frostbyrne/beale-keysearch/blob/main/PREREG.md)
  before the corpus results. Validation: under the pamphlet Declaration, B2 is found at the right offset
  (stage-1 z = 6.7 with the drifting hyphen-joined count, 16.5 hyphen-split). After refinement it reads
  `ihavedepositedinthecountfofbedford…` and passes the held-out test at z = 12.2.

## Results in detail

![B1 run tail](fig/b1_run_tail.png)

*Figure 1. B1's numbers decoded with 1.46 million wrong keys (windows of 24 nineteenth-century books, same number
sequence). Longest run seen: 13. Observed with the pamphlet's Declaration: 17. The three B1 runs are at cipher
positions 43–52 (`aaabbcdeff`), 83–93 (`abbbccccdde`) and 187–203 (`abcdefghiijklmmno`). Under the true word count
the same numbers give `iaabwotltf`, `aabbceactdi` and `obfdetahtipklmmnh`; the runs need the pamphlet's miscounted numbering.*

| statistic (B1 decoded with pamphlet DOI) | observed | wrong-key null (N = 1.46M) | p |
|---|---|---|---|
| longest Gillogly-type run | 17 | max 13; fitted P(≥17) = 1.4×10⁻¹⁰ | < 7×10⁻⁷ (empirical) |
| alphabetic increments (next = prev + 1) | 46 | 19.2 ± 4.6 | z = 5.9 |
| increments outside the three runs | 23 | 17.6 ± 4.4 | 0.13 |
| B3: alphabetic increments | 16 | 23.7 ± 5.3 | 0.95 (no coupling) |
| B2 (genuine, control): increments | 38 | 29.2 ± 6.6 | 0.11 |

![Power](fig/power.png)

*Figure 2. Planted-key recovery on real corpus texts (16,624 B1-like and 17,613 B3-like plants across all four corpora;
single corpus-wide threshold, the conservative version), by number of cumulative miscounts in the simulated encoder.*

**Controls.** Shuffled B1/B3 go through the identical pipeline on 1 text in 10. Real-cipher stage-1 maxima never
exceed shuffled-cipher maxima significantly after correcting for the 32 corpus × convention × cipher tests. The smallest
p is 0.01 (B1, letter index, newspapers), against a Bonferroni threshold of 0.0016. In the newspapers, real B3 sits
consistently *below* its shuffled control (p = 1.00 for an excess), a structural effect of B3's ascending number
sequence, not a key signal. One
apparent difference turned out to be a data bug: duplicated license text in the source dataset. It was found,
fixed, and is documented in the [lab log](https://github.com/Frostbyrne/beale-keysearch/blob/main/results/LOG.md).

**Flagged hits.** Nine hits across Gutenberg reached absolute R ≥ −1.0. All were run through the held-out test,
with the offset chosen on the first half of the cipher only and the second half scored blind. None passed
(z between −2.1 and 4.6, against the threshold of 5). For reference, B2 with its true key gives z = 12.2 and a
held-out LLR of −0.36.

## Forward-scan fingerprint search (plaintext-free)

If B1 or B3 was produced by running a finger forward through *some* text, whether a hoaxer writing gibberish or a
genuine encoder, that text shows the first-occurrence property on almost every short ascending step (F ≈ 0.9–1.0),
whatever the plaintext. The search scores every offset of every text for this property ([pre-registered
Addendum A](https://github.com/Frostbyrne/beale-keysearch/blob/main/PREREG.md)).

| corpus | texts | max F, real B1 / B3 | planted scanning sources recovered (B1-like / B3-like) | candidates |
|---|---|---|---|---|
| Project Gutenberg | 25,800 | 0.697 / 0.705 | 91% / 95% (all reset rates, with miscounts) | 1, rejected (see below) |
| Library of Congress ≤1885 | 42,396 | 0.697 / 0.682 | 92.5% / 96.4% | 0 |
| British Library ≤1885 | 25,423 | 0.697 / 0.653 | 94.4% / 97.0% | 0 |
| Virginia newspapers ≤1885 | 258,269 pages | 0.697 / 0.659 | 93% / 97% | 0 |
| **all** | **351,888** | **0.697 / 0.705** | **92.2% / 96.3%** | 1, rejected |

The one formal candidate, B3 against Vail's *The American Electro-Magnetic Telegraph* (1845), sits in a run of
repeated "A B C … Z" alphabet tables. There, jittered steps reach F = 0.61 as well, so the real steps' excess is only 0.09;
true sources show an excess ≥ 0.44 (Addendum C). **Conclusion: no text in these corpora was forward-scanned to
make B1 or B3.**

## Key-free homophonic solving: B2 yes, B1/B3-type ciphers no

A simulated-annealing homophonic solver (`src/homsolve.c`: letter 6-gram model with stupid backoff, plus a book-cipher
prior on symbol letters; run on Actions) **deciphers B2 without the key**: 95.3% agreement with the Declaration decode,
reading `ihavedepositedinthecountyofbedfordaboutfourmilesfrombufordsinanexcavationorvault…` (it even corrects the
encoder's slips: *county*, *four*, *Buford's*, *excavation*). On 20 synthetic book ciphers with known plaintext at B1/B3's
homophone density (about 300 symbols over 520–618 numbers, about 2 uses per symbol, versus B2's 4.2), the same solver
reaches only 6–20% accuracy. For B1-like prose, the objective scores the wrong solution higher than the true plaintext
(by 0.03–0.15 nats per letter), so this is an information limit, not a search failure. For B3-like names lists, the
English model also fits names poorly. Real B1 and B3 score inside their shuffled-control ranges, which is uninformative given that power.
**Conclusion: B1 and B3 cannot be solved without a key by this class of methods; B2 can.** This quantifies the
qualitative "too many homophones" point (Pelling 2018). Results: `results/homsolve_summary.json`, `results/homsolve_truthgap.json`.

## Acknowledgments

The Declaration-coupling result for B1 and B3 was reproduced by M.-Y. Hsieh, running the project's code with a separate set of wrong keys (830,076 windows); the key-text search was not re-run.

## Limitations

* A negative result covers only the corpora and conventions scanned. A private letter, an unprinted
  manuscript, or a local almanac that was never digitised cannot be excluded.
* The language model is English. A non-English plaintext, or a second layer of encryption on top of the book
  cipher, would not be detected (prior work tested several such layers on the Declaration decode).
* Power for B3-like names lists is lower than for prose, because names have weaker quadgram structure.

## Reproduce

```
gcc -O3 -march=native -shared -fPIC -o src/libengine.so src/engine.c -lm
python src/doi_coupling.py --extended <some 19th-century .txt files>   # result 1
python src/scan.py gutenberg <parquet shard> out/pg_0                  # one shard of the search
python src/aggregate.py results/summary.json 'results/artifacts/**/*.jsonl.gz'
```
The full search runs on free GitHub Actions runners (`.github/workflows/scan.yml`).
