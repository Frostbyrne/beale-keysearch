---
title: "The Beale Ciphers B1 and B3: A Pre-registered, Power-calibrated Key-text Search of 351,559 Pre-1885 Texts, and Key-specific Tests of How the Numbers Were Made"
author: "beale-keysearch project (AI-conducted; see *Use of Artificial Intelligence*)"
date: "December 2026 · code, data and raw results: https://github.com/Frostbyrne/beale-keysearch (v1.0)"
---

## Abstract

We revisit Beale ciphers B1 and B3 with three key-specific tests. Each is reproducible from released code and calibrated
against explicit null models.

1. **Gillogly runs.** Decoded with the 1885 pamphlet's Declaration of Independence, B1 shows three long alphabetic runs,
   including `abcdefghiijklmmno`. Keeping B1's exact numbers but substituting 1.46 million wrong keys never produces a run
   longer than 13. A tail fit gives P(run ≥ 17) ≈ 1.4×10⁻¹⁰ per wrong key. The runs appear only under the pamphlet's
   miscounted word numbering, so B1 was built from that copy of the Declaration and cannot be a book cipher on another text.
2. **B3 and the Declaration.** B3 shows no coupling to the Declaration. It lacks the "first-occurrence" fingerprint that a
   forward scan of a key necessarily leaves: 35% of its short ascending steps, against 37 ± 3% for wrong keys and 95–100%
   for simulated scanners. This refutes the forward-scanning hoax mechanism recently fitted to B3.
3. **Key-text search.** A pre-registered search scored every start offset of 351,559 texts and newspaper pages available
   before 1885 (8.8 billion words: Project Gutenberg, Library of Congress, British Library, and Virginia newspapers from
   Chronicling America). It used four numbering conventions and drift-tolerant decoding. It found no key. Synthetic keys
   planted in the same texts measure power at 85–93% (B1-like) and 58–75% (B3-like). A plaintext-free forward-scan
   fingerprint search over the same texts found no source text either (92–96% power).

## 1 Background and prior work

B2 decodes as a word-initial book cipher on the Declaration of Independence (DOI), and its encoder miscounted the DOI in
several places [Mateer 2013]. Decoding B1 with the same DOI gives Gillogly's alphabetic strings [Gillogly 1980]; their
dependence on the miscounted numbering was noted by Pelling (2018). Statistical studies argue that B1 and B3 differ from
B2 [Hammer 1971; Wase 2020, 2021; Campanelli 2022]. Two 2026 studies model hoax construction [holarchic 2026; Hsieh 2026].
Both state that the Gillogly strings lack a likelihood under "genuine cipher, other key". The largest previous
key-text search decoded 8,594 Gutenberg texts from word 1 (or in 500-word steps) under one convention. It had no tolerance
for miscounts and no calibrated null or power.

## 2 Data

B1 (520 numbers), B2 (762) and B3 (618) are taken from the validated Wikisource transcription of the 1885 pamphlet and
checked against the scan. B2 positions 570 (`108`) and 666 (`440`) match the pamphlet; later copies read `10, 8` and `40`.
B3 position 580 (`63` vs `73`) is unresolved at the available scan resolution. The DOI is used as printed in the pamphlet
(pp. 17–20), with three numberings: true count, hyphen-split, and *pamphlet* (resynchronised to the printed word-count
markers). Decoding B2 under the pamphlet numbering yields the known plaintext together with its known encoder errors.

## 3 B1 was built from the pamphlet's miscounted Declaration

Statistic: the longest run in which each decoded letter equals its predecessor or follows it in the alphabet. If B1 were a
book cipher on some unknown key K, the DOI would be just another wrong key. We therefore keep B1's exact number sequence
and decode it with wrong keys: every third offset of 24 nineteenth-century books (N = 1,461,746), with numbers above the
DOI length masked as for the DOI itself.

| B1, decoded with the pamphlet DOI | observed | wrong-key null |
|---|---|---|
| longest run | 17 | max 13; P(≥17) ≈ 1.4×10⁻¹⁰ (log-linear tail fit, slope −1.69 per letter) |
| alphabetic increments (next = prev + 1) | 46 | 19.2 ± 4.6 (z = 5.9) |
| increments outside the three runs (≥ 6) | 23 | 17.6 ± 4.4 (p = 0.13) |

The runs lie at positions 43–52 (`aaabbcdeff`), 83–93 (`abbbccccdde`) and 187–203. Under the true word count the same numbers
read `iaabwotltf`, `aabbceactdi` and `obfdetahtipklmmnh`. B3 (increments z = −1.4) and the genuine B2 (z = 1.3) show no comparable structure.
So B1 contains three stretches whose numbers were chosen from the miscounted DOI, letter by alphabetical letter, while the
rest of B1 is unrelated to the DOI. Neither "a DOI book cipher" nor "a book cipher on another key" is compatible with this.

## 4 B3 was not made by scanning the Declaration forward

B3's numbers climb in runs (serial correlation 0.62). The best-fitting hoax model of holarchic (2026) explains this as a hoaxer
taking made-up letters and moving to the *nearest-forward* word with each initial. That mechanism has a sharp, key-specific
consequence. On every short ascending step c_i → c_{i+1} (gap ≤ 60), word c_{i+1} is the *first* word after c_i with initial
K[c_{i+1}]. Let F be the share of steps with this property.

| key for B3 | F |
|---|---|
| holarchic's own 1,311-word DOI list | 0.346 (0.362 with ±1 tolerance) |
| pamphlet DOI, 3 numberings × shifts −30…+30, ±1 tolerance (183 variants) | best 0.454 |
| wrong keys (169 windows of other books) | 0.370 ± 0.034, max 0.458 |
| simulated forward scanner, reset rates 0.01–0.65, with miscounts | 0.95–1.00 |

B3's ascending structure therefore did not come from scanning the DOI. It came either from scanning a different text
(Section 6 searches for one) or from a process that never consulted a key.

## 5 Key-text search

**Corpora** (texts available before 1885, de-duplicated by content hash):

| corpus | texts | words |
|---|---|---|
| Project Gutenberg, authors born ≤1860 or undated | 25,798 | 1.86 B |
| Library of Congress Selected Digitized Books, dated ≤1885 | 42,396 | 2.91 B |
| British Library digitised books, English, dated ≤1885 | 25,392 | 2.13 B |
| Chronicling America, Virginia newspapers, 58 titles, pages dated 1797–1885 | 257,973 | 1.89 B |

**Conventions.** W1 counts whitespace words with a hyphenated compound as one word; W2 splits hyphenated compounds;
W3 counts every whitespace token, numerals included; L numbers individual letters.

**Stage 1.** Every start offset o is scored by decoding letter(o + c_i − 1). The score is a quadgram log-likelihood ratio
of English against the decode's *own* unigram distribution, which penalises low-entropy decodes. Scores are z-normalised
within each text at nested levels that use only numbers ≤ 150 / 300 / 600 / all, so a key whose count drifts after word T
is still found on its clean prefix.

**Stage 2.** The top five offsets per text, convention and cipher are refined by a drift-tolerant decoder: a cumulative
step function of count shifts (|shift| ≤ 12) on 25-word segments, with a 4-nat penalty per change. Six random offsets per
text are refined in the same way and serve as the null.

**Controls and power.** Shuffled B1 and B3 run on 1 text in 10 and set the family-wise threshold. On 1 text in 20 we plant
a synthetic cipher that uses that real (often OCR) text as its key. B1-like plants encode held-out prose; B3-like plants
encode a names-and-residences list. The simulated encoder follows B2: it prefers low numbers, makes ±1–2 errors, and
makes cumulative miscounts. **Validation:** B2 is found at its correct offset under the pamphlet DOI, and passes the
held-out test at z = 12.2.

**Decision rule.** The rule was pre-registered before any corpus results. A hit becomes a candidate if its zR exceeds every
shuffled-control hit and its refined LLR R ≥ −1.0. A candidate is confirmed only if a blind held-out test passes: shifts,
and in the strict version the offset too, are fitted on the first half of the cipher, and the second half must score
≥ 5σ above the text's null.

**Results.** No non-degenerate candidate survived. Degenerate hits came from dictionary A-sections that decode to
`aaaa…`. The pre-registered readability criterion already excluded them; we made it objective as decode entropy ≥ 2.5 bits,
whereas random English never falls below 3.17 bits. Three letter-index hits in Gutenberg failed the held-out test
(z ≈ 0). Real-cipher stage-1 maxima never exceed shuffled maxima after Bonferroni correction over 32 tests.

| power (planted keys located and passing the rule) | per corpus | single corpus-wide threshold |
|---|---|---|
| B1-like (520 numbers ≤ 2906, prose) | 85–93% | 86% |
| B3-like (618 numbers ≤ 975, names list) | 58–75% | 55% |

Power is 100% with no encoder miscounts. It declines as miscounts accumulate; for B3-like keys it is about 20% at five or more.

## 6 Plaintext-free forward-scan fingerprint search

If B1 or B3 was produced by scanning *any* text forward, whether by a hoaxer writing gibberish or by a genuine encoder,
that text has F ≈ 0.9–1.0 at the right offset, whatever the plaintext. F is computed in O(1) per step from a
previous-occurrence array, at every offset of all corpora and in all conventions. This analysis was pre-registered as an
addendum before it was run. Maximum F over all texts: 0.697 for B1 and 0.705 for B3. Planted scanning encoders are
recovered 92% (B1-like) and 96% (B3-like) of the time. The one formal candidate sits in a run of repeated "A B C … Z"
tables in Vail's *American Electro-Magnetic Telegraph* (1845). Jittered steps reach F = 0.61 there as well, so the
excess is only 0.09, against ≥ 0.44 for true sources, and the candidate was rejected.

## 6b Key-free homophonic solving

A simulated-annealing homophonic solver (letter 6-gram stupid-backoff model plus a word-initial prior on symbol letters)
deciphers B2 without the key at 95.3% agreement with the Declaration decode. On 20 synthetic book ciphers with known
plaintext at B1/B3 homophone density (about 2 uses per symbol versus B2's 4.2), accuracy is 6–20%. For prose, the
objective prefers a wrong solution to the truth by 0.03–0.15 nats per letter: an information limit. Real B1 and B3 score
within their shuffled controls. Key-free solving therefore cannot test B1/B3 at this density, and its failure on them is
uninformative about genuineness.

## 7 Limitations

- A negative result covers only what was scanned. An undigitised letter, manuscript or local printing cannot be excluded.
- The plaintext model is English.
- Power falls with repeated miscounts and for names-list plaintexts.
- Three filters were added after seeing results and are disclosed as amendments: the entropy floor, the specificity
  check, and the strict held-out test. Each removes only degenerate or selection-inflated hits.
- One data bug was found and corrected: 2,346 Gutenberg records had been scanned as license text and were re-scanned.
  It is documented in the project's lab log.

## Use of Artificial Intelligence

The project was designed, coded, run and written by an AI agent (Anthropic's Claude) working autonomously. It ran under
human-set resource limits, with all compute on public GitHub Actions runners. No human verified the analyses before
release. To guard against the known failure modes of automated "solutions", the decision rules were pre-registered in a
public git history before results, every claim has a reproducing script, planted-key power and shuffled controls are
reported, and all problems found during the work are logged publicly (`results/LOG.md`).

## Acknowledgments

The Declaration-coupling result for B1 and B3 was reproduced by M.-Y. Hsieh, running the project's code with a separate set of wrong keys (830,076 windows); the key-text search was not re-run.

## References

Campanelli, A. (2022). A statistical cryptanalysis of the Beale ciphers. *Cryptologia*.
Gillogly, J. J. (1980). The Beale cipher: a dissenting opinion. *Cryptologia* 4(2).
Hammer, C. (1971). Signature simulation and certain cryptographic codes. *CACM* 14(1).
holarchic (2026). beale-ciphers. https://github.com/holarchic/beale-ciphers
Hsieh, M.-Y. (2026). A reproducible re-examination of Beale ciphers B1 and B3. *Cryptologia*, doi:10.1080/01611194.2026.2698071.
Mateer, T. (2013). Cryptanalysis of Beale cipher number two. *Cryptologia*.
Nuhn, M., Schamper, J., Ney, H. (2014). Improved decipherment of homophonic ciphers. *EMNLP*.
Pelling, N. (2018). Beale ciphers posts, ciphermysteries.com.
Wase, V. (2020). The role of base 10 in the Beale papers. *HistoCrypt 2020*. — (2021). Benford's law in the Beale ciphers. *Cryptologia* 45(3).
