# Outreach plan and log

Principle: only verified results, one well-formed note per venue, no hype. File once the corpus scans are complete
and v1.0 is tagged.

## Planned items

| # | venue | why | status |
|---|---|---|---|
| 1 | GitHub issue on `holarchic/beale-ciphers` | Result 1 supplies the "likelihood for the Gillogly strings under genuine-with-another-key" their README says is missing. Result 3 directly tests their B3 forward-scan model and finds no fingerprint against the Declaration. | not yet filed |
| 2 | GitHub issue on `myhsieh1002/beale-cipher-analysis` (Hsieh, *Cryptologia* 2026) | The same two results bear on their hoax posterior; our search extends their ~10-candidate key test to 90k+ texts with measured power. | not yet filed |
| 3 | Cipher Mysteries (Nick Pelling), comment on the most recent Beale post | the community hub for Beale analysis; Pelling's 2018 posts on B1's miscounted-DOI decoding are prior art we cite | draft below (blog comments may need manual posting) |

## Draft texts

### 1/2. GitHub issue (adapt the first paragraph per repo)

**Title:** Two key-specific tests relevant to your hoax analysis (Gillogly-string likelihood; B3 forward-scan fingerprint)

**Body:**
Thank you for publishing your code and data; it made this easy to build on. I ran two tests that bear directly on
your conclusions, plus a large calibrated key search. All of it is reproducible from
https://github.com/Frostbyrne/beale-keysearch (write-up: https://frostbyrne.github.io/beale-keysearch/).

1. *Gillogly strings under "genuine with another key".* Keep B1's exact numbers and swap the pamphlet Declaration
   for 1.46M wrong keys (windows of 19th-century books). The longest Gillogly-type run never exceeds 13. The fitted
   tail gives P(run ≥ 17) ≈ 1.4e-10, and the three runs (positions 43–52, 83–93, 187–203) appear only under the
   pamphlet's miscounted numbering. Outside those runs B1 shows no Declaration coupling (z = 1.2).
   (`src/doi_coupling.py`, `results/doi_coupling*.json`)
2. *B3 forward-scan fingerprint.* If B3 had been produced by scanning forward through the Declaration for words
   with made-up initials, each short ascending step would land on the first word with that initial after the
   previous word. Observed: 34% of B3's 240 such steps, against 35% ± 3.5% for wrong keys. The best of 183
   numberings/shifts with ±1 tolerance reaches 45%, matching the random-window maximum (46%). A simulated scanner
   gives 95–100%. (`src/scan_fingerprint.py`, `results/scan_fingerprint_doi*.json`)
3. *Key search.* RESULT_SUMMARY

Happy to be corrected if I've misread your model.

### 3. Cipher Mysteries comment
Short version of the same three points with the two links.

## Log
(none filed yet)
