"""Summarise key-free solver runs: accuracy on synthetic ciphers (known plaintext) and on B2 (vs the Declaration
decode), and the best per-letter score for B1/B3 against their shuffled controls."""
import json, glob, os, sys, collections, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
truth = json.load(open(R / "hom" / "truth.json"))
C = json.load(open(R / "data" / "ciphers.json")); D = json.load(open(R / "data" / "doi_numberings.json"))["pamphlet"]
truth["B2"] = "".join(D[n - 1][0].lower() if n <= len(D) else "?" for n in C["B2"])
best = {}
for p in glob.glob(sys.argv[1] + "/**/*.out", recursive=True):
    name = os.path.basename(p).rsplit("_s", 1)[0]
    parts = open(p).read().split()
    if len(parts) < 5: continue
    S, q, dec = float(parts[2]), float(parts[3]), parts[4]
    if name not in best or S > best[name][0]: best[name] = (S, q, dec)
rows = {}
for name, (S, q, dec) in sorted(best.items()):
    acc = sum(a == b for a, b in zip(dec, truth[name])) / len(dec) if name in truth else None
    rows[name] = dict(S=S, q=q, acc=acc, decode=dec[:120])
grp = collections.defaultdict(list)
for name, r in rows.items():
    key = name.split("_")[0].rstrip("0123456789") if "shuf" in name else name.split("_")[0]
    grp[key].append(r)
summ = {k: dict(n=len(v), q=[round(r["q"], 3) for r in v], acc=[round(r["acc"], 3) for r in v if r["acc"] is not None]) for k, v in grp.items()}
json.dump(dict(rows=rows, groups=summ), open(R / "results" / "homsolve_summary.json", "w"), indent=1)
for k, v in summ.items(): print(k, v)
for k in ("B1", "B3", "B2"):
    if k in rows: print(k, rows[k]["q"], rows[k]["decode"][:100])
