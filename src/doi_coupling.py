"""Were B1/B3's numbers chosen with the Declaration of Independence (DOI) in hand?

Key-agnostic null ("genuine cipher with some other key"): if B1 were a book cipher on an unknown key K,
the DOI would be just another wrong key, so the letters DOI[c_i] would behave like the letters of ANY wrong
key at the same numbers. We keep the cipher's exact number sequence and replace the DOI with wrong keys:
  (a) the DOI cyclically rotated by k words (k far from 0), and
  (b) every window of a held-out set of 19th-century texts.
Statistics, computed on the decoded letter sequence:
  run   = longest run in which each letter equals the previous one or is one step further in the alphabet (Gillogly-type run)
  inc   = number of adjacent pairs with next == prev + 1 (alphabetic increments, Jarlve-style)
  incq  = number of adjacent pairs with 0 < next - prev <= 2 (loose increments)
Empirical one-sided p-value = (1 + #null >= obs) / (1 + N); a Gaussian tail z is also reported for inc."""
import json, sys, re, numpy as np, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.load(open(ROOT / "data" / "ciphers.json"))
DOI = json.load(open(ROOT / "data" / "doi_numberings.json"))["pamphlet"]
doi = np.array([ord(w[0].lower()) - 97 if w[0].isalpha() else 255 for w in DOI], dtype=np.int16)

def stats_batch(L):
    """L: (n_windows, nc) int16 letters (255 = unknown). Returns run, inc, incq arrays."""
    d = L[:, 1:] - L[:, :-1]
    valid = (L[:, 1:] < 26) & (L[:, :-1] < 26)
    inc = ((d == 1) & valid).sum(1)
    incq = ((d > 0) & (d <= 2) & valid).sum(1)
    step = ((d == 0) | (d == 1)) & valid
    # longest run of consecutive True in step (+1 letters)
    run = np.zeros(L.shape[0], dtype=np.int32); cur = np.zeros(L.shape[0], dtype=np.int32)
    for j in range(step.shape[1]):
        cur = np.where(step[:, j], cur + 1, 0); run = np.maximum(run, cur)
    return run + 1, inc, incq

def decode_windows(key, cip, offsets):
    cip = np.asarray(cip) - 1
    idx = offsets[:, None] + cip[None, :]
    out = np.full(idx.shape, 255, dtype=np.int16)
    ok = (idx >= 0) & (idx < len(key))
    out[ok] = key[idx[ok]]
    return out

def text_key(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    a = t.find("*** START"); b = t.find("*** END")
    if a >= 0: t = t[t.find("\n", a):b]
    t = t.replace("-", " ")
    return np.array([ord(w[0].lower()) - 97 for w in re.findall(r"[A-Za-z][A-Za-z']*", t)], dtype=np.int16)

def main(null_texts):
    res = {}
    for name in ("B1", "B2", "B3"):
        cip = np.array(C[name]); nc = len(cip)
        cin = cip[cip <= len(doi)]                      # DOI-decodable subsequence
        # observed: decode with DOI; numbers beyond DOI length -> unknown (kept in place)
        obs = decode_windows(doi, cip, np.array([0]))
        orun, oinc, oincq = [int(x[0]) for x in stats_batch(obs)]
        # null (a): DOI rotations (cyclic key, all numbers decodable as for DOI)
        ks = np.arange(20, len(doi) - 20)
        cyc = np.concatenate([doi, doi, doi])
        La = decode_windows(cyc, np.where(cip <= len(doi), cip, 10**6), ks)  # beyond-DOI numbers stay unknown
        ra, ia, qa = stats_batch(La)
        # null (b): windows of held-out texts, padded so beyond-DOI numbers stay unknown
        rb, ib, qb = [], [], []
        cip_b = np.where(cip <= len(doi), cip, 10**7)
        for p in null_texts:
            key = text_key(p)
            offs = np.arange(0, len(key) - len(doi), 3)
            for s in range(0, len(offs), 20000):
                r_, i_, q_ = stats_batch(decode_windows(key, cip_b, offs[s:s + 20000]))
                rb.append(r_); ib.append(i_); qb.append(q_)
        rb, ib, qb = map(np.concatenate, (rb, ib, qb))
        def p(nullv, o): return (1 + int((nullv >= o).sum())) / (1 + len(nullv))
        res[name] = dict(n=nc, n_in_doi=int(len(cin)), observed=dict(run=orun, inc=oinc, incq=oincq),
            null_rot=dict(N=len(ra), run_max=int(ra.max()), p_run=p(ra, orun), inc_mean=float(ia.mean()), inc_sd=float(ia.std()),
                          z_inc=float((oinc - ia.mean()) / ia.std()), p_inc=p(ia, oinc), p_incq=p(qa, oincq)),
            null_texts=dict(N=len(rb), run_max=int(rb.max()), p_run=p(rb, orun), inc_mean=float(ib.mean()), inc_sd=float(ib.std()),
                            z_inc=float((oinc - ib.mean()) / ib.std()), p_inc=p(ib, oinc),
                            z_incq=float((oincq - qb.mean()) / qb.std()), p_incq=p(qb, oincq),
                            run_hist={int(k): int(v) for k, v in zip(*np.unique(rb, return_counts=True))}))
        print(name, json.dumps(res[name]["observed"]), "rot:", {k: round(v, 6) if isinstance(v, float) else v for k, v in res[name]["null_rot"].items()})
        print("   texts:", {k: (round(v, 8) if isinstance(v, float) else v) for k, v in res[name]["null_texts"].items() if k != "run_hist"})
    json.dump(res, open(ROOT / "results" / "doi_coupling.json", "w"), indent=1)


def extended(null_texts):
    """Run-localisation, masked test, numbering comparison and tail extrapolation for B1."""
    import math
    D = json.load(open(ROOT / "data" / "doi_numberings.json"))
    cip = np.array(C["B1"])
    out = {}
    # numbering comparison
    for k, w in D.items():
        key = np.array([ord(x[0].lower()) - 97 for x in w], dtype=np.int16)
        L = decode_windows(key, np.where(cip <= len(key), cip, 10**6), np.array([0]))
        r, i, q = stats_batch(L)
        out.setdefault("numberings", {})[k] = dict(run=int(r[0]), inc=int(i[0]))
    obs = decode_windows(doi, np.where(cip <= len(doi), cip, 10**6), np.array([0]))[0]
    d = obs[1:] - obs[:-1]; v = (obs[1:] < 26) & (obs[:-1] < 26)
    step = ((d == 0) | (d == 1)) & v
    runs = []; i = 0
    while i < len(step):
        if step[i]:
            j = i
            while j < len(step) and step[j]: j += 1
            if j - i + 1 >= 6: runs.append([int(i), int(j)])
            i = j
        else: i += 1
    mask = np.ones(len(obs) - 1, bool)
    for a, b in runs: mask[a:b] = False
    s = "".join(chr(97 + x) if x < 26 else "#" for x in obs)
    out["runs_ge6"] = [dict(start=a, end=b, letters=s[a:b + 1], numbers=cip[a:b + 1].tolist()) for a, b in runs]
    cb = np.where(cip <= len(doi), cip, 10**7)
    nm, rr = [], []
    for p in null_texts:
        key = text_key(p)
        for s0 in range(0, max(0, len(key) - 1400), 60000):
            offs = np.arange(s0, min(s0 + 60000, len(key) - 1400), 3)
            if len(offs) == 0: continue
            L = decode_windows(key, cb, offs)
            dd = L[:, 1:] - L[:, :-1]; vv = (L[:, 1:] < 26) & (L[:, :-1] < 26)
            nm.append((((dd == 1) & vv)[:, mask]).sum(1)); rr.append(stats_batch(L)[0])
    nm = np.concatenate(nm); rr = np.concatenate(rr)
    o = int((((d == 1) & v)[mask]).sum())
    out["masked_inc"] = dict(obs=o, N=len(nm), null_mean=float(nm.mean()), null_sd=float(nm.std()),
                             z=float((o - nm.mean()) / nm.std()), p=(1 + int((nm >= o).sum())) / (1 + len(nm)))
    ks = np.arange(6, int(rr.max()) + 1)
    sv = np.array([(rr >= k).mean() for k in ks]); ok = sv * len(rr) >= 5
    b, a = np.polyfit(ks[ok], np.log(sv[ok]), 1)
    out["run_tail"] = dict(N=len(rr), max_null_run=int(rr.max()), survival={int(k): float(x) for k, x in zip(ks, sv)},
                           loglinear_slope=float(b), extrapolated_P_run_ge_17=float(math.exp(a + b * 17)))
    json.dump(out, open(ROOT / "results" / "doi_coupling_b1_extended.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "run_tail"}, indent=1)); print(out["run_tail"])

if __name__ == "__main__":
    if sys.argv[1] == "--extended": extended(sys.argv[2:])
    else: main(sys.argv[1:])
