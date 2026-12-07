"""Specificity check for fingerprint hits (PREREG addendum C, post hoc): compare F for the cipher's real ascending steps
with F for the same steps jittered by a random shift d in [-20, 20] (gap preserved). A true forward-scan source gives
F(real) far above F(jitter). A degenerate region (e.g. repeated A-Z alphabet tables) gives a high F for ANY steps."""
import sys, numpy as np, bealelib as bl

def F_steps(key, off, steps):
    prev = {}; ok = 0; n = 0
    for a, b in steps:
        pa, pb = off + a - 1, off + b - 1
        if not (0 <= pa < len(key) and 0 <= pb < len(key)) or key[pb] >= 26: continue
        L = key[pb]; j = pb - 1
        while j > pa and key[j] != L: j -= 1
        ok += (j == pa and key[pa] != L) or j <= pa; n += 1
    return ok / max(n, 1)

def specificity(key, cip, off, T=None, G=60, nj=200, seed=0):
    cip = list(cip); steps = [(a, b) for a, b in zip(cip[:-1], cip[1:]) if b > a and b - a <= G and (T is None or b <= T)]
    f = F_steps(key, off, steps); rng = np.random.default_rng(seed)
    fj = np.array([F_steps(key, off, [(a + d, b + d) for (a, b), d in zip(steps, rng.integers(-20, 21, len(steps)))]) for _ in range(nj)])
    return f, fj.mean(), fj.std(), (f - fj.mean()) / max(fj.std(), 1e-9), len(steps)

if __name__ == "__main__":
    path, conv, cname, off = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); T = int(sys.argv[5]) if len(sys.argv) > 5 else None
    key = bl.tokenize(open(path, "rb").read(), bl.CONVS.index(conv))
    f, m, s, z, n = specificity(key, bl.CIPHERS[cname], off, T)
    print(f"F(real)={f:.3f}  F(jitter)={m:.3f}±{s:.3f}  specificity z={z:.1f}  steps={n}")
