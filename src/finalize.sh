#!/bin/bash
# Final combined aggregation + figures + release bundle (run after all scans finish).
set -e
cd "$(dirname "$0")/.."
PY=.venv/bin/python
nice -n 19 $PY src/aggregate.py results/summary_news.json 'results/artifacts/news/**/*.jsonl.gz' > /dev/null
nice -n 19 $PY src/aggregate_fp.py results/summary_fp_news.json 'results/artifacts/news/**/*.jsonl.gz' > /dev/null
nice -n 19 $PY src/aggregate.py results/summary_all.json 'results/artifacts/v1/**/*.jsonl.gz' 'results/artifacts/redo/**/*.jsonl.gz' \
   'results/artifacts/loc/**/*.jsonl.gz' 'results/artifacts/bl/**/*.jsonl.gz' 'results/artifacts/news/**/*.jsonl.gz' > /dev/null
nice -n 19 $PY src/aggregate_fp.py results/summary_fp_all.json 'results/artifacts/fp_pg/**/*.jsonl.gz' 'results/artifacts/fp_loc/**/*.jsonl.gz' \
   'results/artifacts/bl/**/*.jsonl.gz' 'results/artifacts/news/**/*.jsonl.gz' > /dev/null
nice -n 19 $PY src/figures.py
mkdir -p /home/frost/beale/release
for d in v1 redo loc bl news fp_pg fp_loc; do tar -C results/artifacts -cf release/raw_$d.tar $d; done
ls -la release
