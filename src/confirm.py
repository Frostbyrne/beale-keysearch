"""Held-out confirmation test for a candidate key (PREREG.md).
Drift shifts are fitted on the FIRST half of the cipher only; the second half is decoded with those
shifts frozen and scored (quadgram LLR vs the decode's own unigram model). The same procedure on
NNULL random offsets of the same text gives the null. Reports z of the held-out score.
usage: confirm.py TEXTFILE CONV(W1|W2|W3|L) CIPHER(B1|B3|...) OFFSET [NNULL]"""
import sys, numpy as np
import bealelib as bl

def llr(letters):
    x = np.array([ord(c) - 97 if c != "?" else 26 for c in letters])
    ok = x < 26
    cnt = np.bincount(x[ok], minlength=26); known = ok.sum()
    lf = np.log((cnt + 0.5) / (known + 13.0))
    s = 0.0; n = 0
    for i in range(3, len(x)):
        if (x[i - 3:i + 1] < 26).all():
            s += bl.Q4[((x[i - 3] * 26 + x[i - 2]) * 26 + x[i - 1]) * 26 + x[i]] - lf[x[i]]; n += 1
    return s / max(n, 1)

def heldout(key, cip, off):
    h = len(cip) // 2
    _, delta, _ = bl.refine(key, cip[:h], off)
    full = np.zeros(bl._lib.refine_nseg(int(max(cip)), 25), dtype=np.int32)
    full[:len(delta)] = delta
    if len(delta): full[len(delta):] = delta[-1]          # carry the last fitted shift forward
    return llr(bl.decode_delta(key, cip[h:], off, full)), bl.decode_delta(key, cip, off, full)

def strict(key, cip, near=None, window=None):
    """Offset chosen by stage 1 + refinement on the FIRST half only; second half scored with frozen shifts."""
    h = len(cip) // 2
    n, hits, st = bl.score_tokens(key, cip[:h], K=5, cover=int(max(cip)))
    best = max(hits, key=lambda x: bl.refine(key, cip[:h], x["off"])[0])
    return heldout(key, cip, best["off"])[0], best["off"]

def main():
    path, conv, cname, off = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    nnull = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5].isdigit() else 200
    key = bl.tokenize(open(path, "rb").read(), bl.CONVS.index(conv))
    cip = bl.CIPHERS[cname]
    if "--strict" in sys.argv:
        obs, off2 = strict(key, cip)
        rng = np.random.default_rng(0)
        null = np.array([heldout(key, cip, int(rng.integers(0, len(key) - max(cip))))[0] for _ in range(nnull)])
        print(f"STRICT held-out LLR {obs:.3f} at offset {off2}  null {null.mean():.3f}±{null.std():.3f}  z={(obs-null.mean())/null.std():.1f}")
        return
    obs, dec = heldout(key, cip, off)
    rng = np.random.default_rng(0)
    null = np.array([heldout(key, cip, int(rng.integers(0, len(key) - max(cip))))[0] for _ in range(nnull)])
    z = (obs - null.mean()) / null.std()
    print(f"held-out LLR {obs:.3f}  null {null.mean():.3f}±{null.std():.3f} (max {null.max():.3f})  z={z:.1f}  PASS={z >= 5}")
    print(dec)

if __name__ == "__main__":
    main()
