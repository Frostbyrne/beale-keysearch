"""Aggregate the forward-scan fingerprint search (PREREG addendum A).
Candidate: z > max z of any shuffled-control hit in the same convention AND F >= 0.70.
Power: planted forward-scanning encoders (B1scan/B3scan) located (±12) AND passing the same rule.
usage: aggregate_fp.py OUT_JSON GLOB..."""
import gzip, json, sys, glob, collections, numpy as np
FMIN = 0.70

def main():
    out = sys.argv[1]; paths = sorted(set(sum((glob.glob(g, recursive=True) for g in sys.argv[2:]), [])))
    hits = collections.defaultdict(list); plants = []; seen = set(); nb = collections.Counter()
    for p in paths:
        with gzip.open(p, "rt") as f:
            for line in f:
                r = json.loads(line)
                ck = r.get("h") or tuple(r["ntok"])
                if "fp" not in r or ck in seen: continue
                seen.add(ck); nb[r["src"]] += 1
                for k, v in r["fp"].items():
                    for h in v["hits"]:
                        hits[k].append((h[0], h[3], r["src"], r["id"], r["title"][:60], r.get("year"), h[1], h[2]))
                for q in r.get("fp_plant", []): plants.append(q)
    S = {"n_books": dict(nb), "conventions": {}}
    for conv in ("W1", "W2", "W3", "L"):
        thr = max([h[0] for c in ("B1shuf", "B3shuf") for h in hits.get(f"{conv}:{c}", [])] or [np.inf])
        cs = {"threshold_z": float(thr)}
        for c in ("B1", "B3", "B1shuf", "B3shuf"):
            hs = hits.get(f"{conv}:{c}", [])
            if not hs: continue
            hs.sort(key=lambda h: -h[0])
            cand = [h for h in hs if h[0] > thr and h[1] >= FMIN] if not c.endswith("shuf") else []
            cs[c] = {"n_hits": len(hs), "max_z": hs[0][0], "max_F": max(h[1] for h in hs),
                     "n_F_ge_0.7": sum(h[1] >= FMIN for h in hs), "n_candidates": len(cand),
                     "top": [dict(z=h[0], F=h[1], src=h[2], id=h[3], title=h[4], year=h[5], off=h[6], lev=h[7]) for h in hs[:10]],
                     "candidates": [dict(z=h[0], F=h[1], src=h[2], id=h[3], title=h[4], year=h[5], off=h[6], lev=h[7]) for h in cand[:100]]}
        S["conventions"][conv] = cs
    thr = S["conventions"]["W1"]["threshold_z"]
    pw = {}
    for kind in ("B1scan", "B3scan"):
        ps = [q for q in plants if q["kind"] == kind]
        if not ps: continue
        ok = [q["hit"] and q["z"] > thr and q["F"] >= FMIN for q in ps]
        by = collections.defaultdict(list)
        for q, o in zip(ps, ok): by[str(q["reset"])].append(o)
        pw[kind] = {"n": len(ps), "located": float(np.mean([q["hit"] for q in ps])), "power": float(np.mean(ok)),
                    "by_reset": {k: [len(v), float(np.mean(v))] for k, v in sorted(by.items())},
                    "median_F": float(np.median([q["F"] for q in ps]))}
    S["power"] = pw
    json.dump(S, open(out, "w"), indent=1)
    print(json.dumps({"n_books": S["n_books"], "power": pw}, indent=1))
    for conv, cs in S["conventions"].items():
        print(conv, "thr %.2f" % cs["threshold_z"], {c: (v["n_hits"], round(v["max_z"], 2), round(v["max_F"], 3), v["n_F_ge_0.7"], v["n_candidates"])
                                                  for c, v in cs.items() if c != "threshold_z"})

if __name__ == "__main__":
    main()
