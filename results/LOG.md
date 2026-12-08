# Lab log (honest record of problems found and how they were handled)

* **2026-12-07, false-positive mechanism in OCR front matter (found in local testing, before corpus runs).** A fixed
  word-initial background in the LLR rewarded rare letters (`x` from roman numerals) in tables of contents. Fix:
  score against the decode's own unigram distribution, and require ≥90% decodable positions per window. Both
  changes were made, and PREREG.md amended, before any corpus results.
* **2026-12-07, Gutenberg license-section bug.** In 2,346 Hugging Face Gutenberg records the main START marker
  has a nonstandard format, so the header stripper matched `*** START: FULL LICENSE ***` and only the license
  text (~2,660 words) was scanned. Symptom: a spurious "real B3 beats shuffled B3" stage-1 difference under W3
  (Mann-Whitney p = 2e-14), driven by one license text counted hundreds of times. Fix: regex markers, a content
  hash per record, deduplication in the aggregator, and a targeted re-scan (`tag=redo`) of the affected IDs.
  After deduplication the difference vanishes (p = 0.67).
* **Held-out test refinement (disclosed deviation; stricter than pre-registered).** The pre-registered held-out
  test refits drift shifts on the first half, but the candidate offset itself was chosen by stage 1 using the
  whole cipher, which inflates the held-out score of a selected offset (candidate pg30130 reached z = 3.6, still
  < 5). The strict version chooses the offset on the first half only. All candidates fail both versions.
* **Letter-index convention (L).** Its null R baseline (≈ −1.35) sits much closer to the −1.0 floor than the word
  conventions' (≈ −1.8), so the frozen rule admits a few gibberish "candidates" in L. Every one was run through
  the held-out test and failed (z ≈ 0).
* **Gutenberg flagged hits, strict held-out test** (`results/candidates_gutenberg_strict.txt`): pg30130, pg18539, pg7891 (L/B1) and
  pg39091 (W3/B1) give z between −2.1 and 0.5. pg62264 (W1/B3) gives z = 4.6, below 5. Its decode is the degenerate `uaaaaaaaaaaaf…`
  from a list-like region, and its absolute held-out LLR (−1.67) is far from the −0.36 that B2's true key gives. Not a decipherment.
* **Dictionary-degenerate hits (LoC).** 56 hits under the frozen rule were all A-sections of 19th-century dictionaries
  (Johnson, Webster, "The readable dictionary"), decoding to `aaaa…` (entropy 0.3–0.9 bits). Rejected by the
  pre-registered readability criterion, made objective in PREREG Addendum B (entropy ≥ 2.5 bits).
* **Fingerprint candidate pg61533 (Vail, *The American Electro-Magnetic Telegraph*, 1845), B3, W1/W2, numbers ≤150.**
  F = 0.70, z = 7.2. The window is a run of repeated "A B C … Z" alphabet tables (the printing-telegraph section). Jittered
  steps reach F = 0.61, an excess of only 0.09 (z = 3.4), versus an excess ≥ 0.44 for planted true sources. Rejected as a
  degenerate region (PREREG Addendum C).
* **Final (2026-12-08).** All four corpora are complete: 351,559 distinct texts/pages, 8.8 billion words. There are no
  non-degenerate candidates in the main search beyond the Gutenberg letter-index hits that failed the held-out test,
  and the fingerprint search has no candidate beyond the rejected Vail alphabet table. Combined summaries:
  `results/summary_all.json`, `results/summary_fp_all.json`; per-corpus summaries in `results/summary_*.json`. Raw
  per-text records (jsonl.gz) are attached to the v1.0 GitHub release.
