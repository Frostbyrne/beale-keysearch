"""Aggregate scan shards and apply the pre-registered detection rule (PREREG.md).

zR(hit) = (R - mean(nullR of the same book/convention/cipher)) / sd_global(convention, cipher)
where sd_global is the pooled SD of (nullR - book mean) over the corpus. Shuffled-cipher hits give the
empirical family-wise threshold per convention; planted keys give power.
usage: aggregate.py OUT_JSON SHARD_GLOB..."""
import gzip, json, sys, glob, collections, math, numpy as np
HMIN = 2.5   # bits; unigram entropy floor of the stored 60-letter decode (English windows: min 3.17; names: 3.35)
def ent(s):
    s = [c for c in s if c.isalpha()]
    if not s: return 0.0
    n = len(s); c = collections.Counter(s); return -sum(v / n * math.log2(v / n) for v in c.values())

def load(paths):
    for p in paths:
        with gzip.open(p, "rt") as f:
            for line in f:
                yield json.loads(line)

def main():
    out = sys.argv[1]; paths = sorted(set(sum((glob.glob(g, recursive=True) for g in sys.argv[2:]), [])))
    resid = collections.defaultdict(list)       # (conv, cipher) -> nullR residuals
    hits = collections.defaultdict(list)        # (conv, cipher) -> (R, bookmean, z1, meta, decode)
    maxz1 = collections.defaultdict(dict)       # (conv,cipher) -> {bookkey: max stage-1 z}
    plants = []; nbooks = collections.Counter(); ntok = collections.Counter(); seen = set()
    for r in load(paths):
        bk = (r["src"], r["id"])
        ck = r.get("h") or tuple(r["ntok"])          # identical texts under different ids count once
        if bk in seen or ck in seen: continue
        seen.add(bk); seen.add(ck); nbooks[r["src"]] += 1; ntok[r["src"]] += r["ntok"][0]
        for k, v in r["res"].items():
            conv, c = k.split(":")
            nr = np.array(v["nullR"]); nr = nr[nr > -50]
            if len(nr) < 3: continue
            m = nr.mean(); resid[(conv, c)].extend((nr - m).tolist())
            maxz1[(conv, c)][bk] = max(v["maxz"])
            for h in v["hits"]:
                if h[3] < -50: continue
                hits[(conv, c)].append((h[3], m, h[0], {"src": r["src"], "id": r["id"], "title": r["title"], "year": r["year"],
                                                         "off": h[1], "nchg": h[4]}, h[5]))
        for p in r.get("plant", []):
            nr = np.array(p["nullR"]); nr = nr[nr > -50]
            plants.append((p, nr.mean() if len(nr) else np.nan, r["src"]))
    sd = {k: float(np.sqrt(np.mean(np.square(v))) * np.sqrt(6 / 5)) for k, v in resid.items()}
    def z(k, R, m): return (R - m) / sd[k]
    summary = {"n_books": dict(nbooks), "n_tokens_W1": dict(ntok), "sd_null": {":".join(k): v for k, v in sd.items()}, "conventions": {}}
    for conv in ("W1", "W2", "W3", "L"):
        cs = {}
        thr = -np.inf; thr2 = -np.inf
        for c in ("B1shuf", "B3shuf"):
            k = (conv, c)
            if k in hits and hits[k]:
                zs = [z(k, R, m) for R, m, *_ in hits[k]]
                zs2 = [z(k, R, m) for R, m, z1, meta, dec in hits[k] if ent(dec) >= HMIN]
                cs[c] = {"n_hits": len(zs), "max_zR": float(max(zs)), "max_zR_nondegenerate": float(max(zs2)) if zs2 else None,
                         "n_books": len(maxz1[k])}
                thr = max(thr, max(zs)); thr2 = max(thr2, max(zs2) if zs2 else -np.inf)
        for c in ("B1", "B3"):
            k = (conv, c)
            if k not in hits: continue
            scored = sorted(((z(k, R, m), R, z1, meta, dec) for R, m, z1, meta, dec in hits[k]), key=lambda t: -t[0])
            cands = [s for s in scored if s[0] > thr and s[1] >= -1.0]
            cands_nd = [s for s in cands if ent(s[4]) >= HMIN]
            cands2 = [s for s in scored if s[0] > thr2 and s[1] >= -1.0 and ent(s[4]) >= HMIN]
            # real vs shuffled stage-1 maxima on the same books
            ks = (conv, c + "shuf"); common = set(maxz1[k]) & set(maxz1.get(ks, {}))
            ksinfo = None
            if len(common) > 20:
                from scipy.stats import mannwhitneyu
                a = [maxz1[k][b] for b in common]; b_ = [maxz1[ks][b] for b in common]
                ksinfo = {"n": len(common), "mean_real": float(np.mean(a)), "mean_shuf": float(np.mean(b_)),
                          "p_greater": float(mannwhitneyu(a, b_, alternative="greater").pvalue)}
            cs[c] = {"n_hits": len(scored), "n_books": len(maxz1[k]), "threshold_zR": float(thr),
                     "n_candidates": len(cands), "n_candidates_nondegenerate": len(cands_nd),
                     "threshold_zR_secondary": float(thr2), "n_candidates_secondary": len(cands2),
                     "candidates_secondary": [dict(zR=round(s[0], 2), R=round(s[1], 3), z1=s[2], **s[3], decode=s[4]) for s in cands2[:200]],
                     "top": [dict(zR=round(s[0], 2), R=round(s[1], 3), z1=s[2], **s[3], decode=s[4]) for s in scored[:25]],
                     "candidates": [dict(zR=round(s[0], 2), R=round(s[1], 3), z1=s[2], **s[3], decode=s[4]) for s in cands[:200]],
                     "stage1_real_vs_shuf": ksinfo}
        summary["conventions"][conv] = cs
    # power
    pw = {}
    for kind in ("B1like", "B3like"):
        ps = [(p, m, src) for p, m, src in plants if p["kind"] == kind]
        if not ps: continue
        k = ("W1", "B1" if kind == "B1like" else "B3")
        thr = max(summary["conventions"]["W1"].get(x, {}).get("max_zR", -np.inf) for x in ("B1shuf", "B3shuf"))
        rec = [(p["hit"] and z(k, p["R"], m) > thr and p["R"] >= -1.0) for p, m, src in ps]
        thr2 = max((summary["conventions"]["W1"].get(x, {}).get("max_zR_nondegenerate") or -np.inf) for x in ("B1shuf", "B3shuf"))
        rec2 = [(p["hit"] and z(k, p["R"], m) > thr2 and p["R"] >= -1.0) for p, m, src in ps]
        loc = [p["hit"] for p, m, src in ps]
        bysteps = collections.defaultdict(list)
        for (p, m, src), ok in zip(ps, rec): bysteps[min(p["steps"], 5)].append(ok)
        bysrc = collections.defaultdict(list)
        for (p, m, src), ok in zip(ps, rec): bysrc[src].append(ok)
        pw[kind] = {"n": len(ps), "located": float(np.mean(loc)), "power_prereg_rule": float(np.mean(rec)), "power_secondary_rule": float(np.mean(rec2)),
                    "by_miscount_steps": {str(s): [len(v), float(np.mean(v))] for s, v in sorted(bysteps.items())},
                    "by_source": {s: [len(v), float(np.mean(v))] for s, v in bysrc.items()},
                    "median_R": float(np.median([p["R"] for p, m, s in ps]))}
    summary["power"] = pw
    json.dump(summary, open(out, "w"), indent=1)
    print(json.dumps({"n_books": summary["n_books"], "power": pw}, indent=1))
    for conv, cs in summary["conventions"].items():
        for c, v in cs.items():
            print(conv, c, {kk: vv for kk, vv in v.items() if kk not in ("top", "candidates")})
            if "top" in v:
                for t in v["top"][:3]: print("    ", t)

if __name__ == "__main__":
    main()
