# Data

| file | content |
|---|---|
| `ciphers.json` | B1 (520 numbers), B2 (762), B3 (618) from the Wikisource validated (level-4) transcription of the 1885 pamphlet *The Beale Papers* (Commons `File:Beale_Papers.djvu`, pages 20–23), with a `_notes.variants` list. B2 positions 570 (`108`, often copied as `10, 8`) and 666 (`440`, often `40`) were checked against the scan and match the pamphlet. B3 position 580 (`63` vs `73`) cannot be resolved at the available scan resolution. |
| `doi_pamphlet_raw.txt` | The Declaration of Independence exactly as printed in the pamphlet (pages 17–20), including its printed `(N)` word-count markers. |
| `doi_numberings.json` | Three numberings of that text: `plain` (true count, hyphenated = 1 word), `hyphen2` (hyphens split), `pamphlet` (resynchronised to the printed markers, i.e. the miscounted numbering B2's encoder used). Decoding B2 with `pamphlet` gives the known plaintext, including its known encoder errors. |
| `ngram.npz` | Letter quadgram model (20 Project Gutenberg 19th-century books, about 16.8M letters). |
| `plant_prose.txt` | Held-out plaintext (Douglass 1845, Irving 1820, Cooper 1826) used only to plant synthetic keys. |
| `pg_keep.json` | Gutenberg IDs scanned (English; at least one author born ≤1860 or died ≤1885, or no dated author): 40,536 texts. |
| `pg_shards.txt`, `news_vi.txt` | Hugging Face parquet shard lists (manu/project_gutenberg; PleIAs/US-PD-Newspapers, Virginia batches). |
