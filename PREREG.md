# Pre-registration: Beale B1/B3 key-text search

Written and committed **before** any corpus-scale results were looked at (see git history for the timestamp).

## Hypothesis under test
H1: B1 and/or B3 is a word-initial (or letter-index) book cipher whose key text is in the scanned corpus
(Project Gutenberg English texts by authors born ≤1860 or undated; Library of Congress Selected Digitized
Books dated ≤1885), possibly with encoder miscounts or OCR-induced word-count drift.

## Pipeline (frozen)
* Conventions: W1 (whitespace words, hyphen-joined), W2 (hyphen-split), W3 (all whitespace tokens), L (letter index).
  Every start offset in every text is scored (windows where <90% of cipher numbers decode to a letter are skipped) (stage 1: English quadgram vs. the decode's own unigram model,
  z-normalised within the book, at levels T = 150/300/600/all).
* Top 5 offsets per (book, convention, cipher) are refined by the drift-tolerant stage 2 (cumulative shifts in
  25-word segments up to word 600 and 100-word segments beyond, |shift| ≤ 12, acceptance penalty 4 nats),
  giving R = mean LLR per quadgram. Six random offsets per (book, convention, cipher) are refined in the same way (per-book null).
* Controls: shuffled B1/B3 (fixed seeds 101/103) on a deterministic 1-in-10 subset of books; planted synthetic
  keys (B1-like prose, B3-like names list, B2-like encoder with miscounts) on a 1-in-20 subset.

## Detection rule (frozen)
For each hit, zR = (R − mean(nullR)) / sd(nullR), where mean and sd are taken over all random-offset refinements for that
convention and cipher across the corpus.
A hit becomes a **candidate** iff BOTH:
1. zR exceeds the maximum zR attained by ANY shuffled-control hit in the same convention (empirical family-wise null), and
2. R ≥ −1.0 (planted keys typically give R between −0.5 and +1; random keys about −1.8).

A candidate counts as a **decipherment** only if it also passes a held-out test: refine using the quadgrams from the
first half of the cipher only, then score the second half with the shifts frozen. The second-half score must exceed
the null by ≥ 5σ (null = the same procedure on 200 random offsets of the same text), and the plaintext must be
readable English (or a names list for B3) to a reader.

## Power
Power is reported as the planted-key recovery rate: the planted offset is the top refined hit (±12) AND the hit
passes the candidate rule. A negative result is stated only for the corpus and conventions scanned, at the measured power.

## Addendum A (2026-12-07, written before running it): forward-scan fingerprint search
Motivation (found after the main search was frozen): B3 has strong ascending serial structure, but against the
Declaration it shows no "first occurrence after the previous word" property (F at chance under every numbering
and shift; `src/scan_fingerprint.py`). If B3's numbers were produced by scanning forward through SOME text, that
text shows a high F, whatever the plaintext is (gibberish included).
* Statistic: for each start offset, F_T = share of ascending cipher steps (gap ≤ 60, both numbers ≤ T, T = 150/300/600/all)
  whose target word is the first word after the previous word with the same initial letter. Computed for B1 and B3
  under W1/W2/W3/L, with shuffled B1/B3 as controls (the same 1-in-10 subset).
* Candidate: per-book z of F_T exceeds the maximum over all shuffled-control hits in that convention, AND F ≥ 0.70.
* Confirmation: choose the offset on steps from the first half of the cipher only, then compute F on the second half's steps; it
  must exceed the per-text null (200 random offsets) by ≥ 5σ.

## Addendum B (2026-12-07, disclosed post hoc after the Gutenberg/LoC results): degeneracy filter
Dictionaries and glossaries (e.g. the A-section of Johnson's or Webster's dictionary, where every word starts with "a") give
decodes such as `aaaaaaaaaaaaaab…` that pass the zR and R criteria. The pre-registered final criterion ("readable
English or names list") already rejects them. It is now made objective: the stored 60-letter decode must have a
unigram entropy ≥ 2.5 bits. Random 60-letter English windows never fall below 3.17 bits (20,000 samples) and
synthetic names lists never below 3.35, so the filter cannot remove a true decipherment. A *secondary rule* also
recomputes the shuffled-control threshold from non-degenerate hits only; both rules and their power are reported.

## Addendum C (2026-12-07, disclosed post hoc): specificity check for fingerprint hits
Text regions made of repeated alphabet lists (e.g. "A B C … Z" telegraph tables) give a high F for ANY short ascending
steps. A fingerprint candidate must therefore also show specificity: F on the cipher's real steps minus the mean F
on the same steps jittered by a random shift in [−20, 20] (200 jitters) must be ≥ 0.25. Planted forward-scan sources
give an excess of 0.44–0.63 (F ≈ 0.98–1.0); a random window gives ≈ 0. Tool: `src/fp_specificity.py`.
