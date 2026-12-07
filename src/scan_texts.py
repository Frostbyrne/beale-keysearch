"""Run the full key-search pipeline (stage 1 + drift-tolerant refinement + per-text null + forward-scan
fingerprint) on arbitrary local plain-text files. zR uses the corpus null SD from results/summary_gutenberg.json.
usage: scan_texts.py OUT_JSON FILE..."""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bealelib as bl
from multiprocessing import Pool
SD = json.load(open(os.path.join(bl.ROOT, "results", "summary_gutenberg.json")))["sd_null"]
def one(path):
    raw = open(path, "rb").read(); rng = np.random.default_rng(0); out = {"file": os.path.basename(path), "res": {}}
    for conv in range(4):
        key = bl.tokenize(raw, conv)
        for c in ("B1", "B3"):
            cip = bl.CIPHERS[c]
            if len(key) < max(cip) + 50: continue
            n, hits, st = bl.score_tokens(key, cip, K=5)
            best = max(((bl.refine(key, cip, h["off"])[0], h) for h in hits), key=lambda t: t[0])
            nullR = [x for x in (bl.refine(key, cip, int(rng.integers(0, n)))[0] for _ in range(40)) if x > -50][:20]
            nf, fh, fst, ns = bl.fingerprint(key, cip, K=1)
            k = f"{bl.CONVS[conv]}:{c}"
            out["res"][k] = dict(windows=n, R=round(best[0], 3), zR=round((best[0] - np.mean(nullR)) / SD[k], 2),
                                 z1=round(best[1]["z"], 2), off=best[1]["off"], fpF=round(fh[0]["F"], 3), fpz=round(fh[0]["z"], 2))
    return out
if __name__ == "__main__":
    with Pool(2) as p: res = p.map(one, sys.argv[2:])
    json.dump(res, open(sys.argv[1], "w"), indent=1)
    for r in res:
        print(r["file"], {k: (v["R"], v["zR"], v["fpF"]) for k, v in r["res"].items()})
