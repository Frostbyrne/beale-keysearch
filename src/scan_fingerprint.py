"""Forward-scan fingerprint: was a cipher produced by running a finger FORWARD through key text K?

If an encoder scans forward from the previous word to the next word starting with the wanted letter, then on an
ascending step c_i -> c_{i+1} (gap <= G) word c_{i+1} is the FIRST word after c_i with initial K[c_{i+1}].
F(K) = share of ascending short steps having this property. It needs no plaintext model (the plaintext may be
gibberish), so it tests the scanning-hoax hypothesis against a SPECIFIC text. Null: the same statistic with wrong
keys (Declaration rotations, windows of other 19th-century books). For an independent key, F depends only on
gap lengths and letter frequencies.
usage: scan_fingerprint.py NULLTEXT..."""
import json, sys, numpy as np, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from doi_coupling import C, doi, text_key

def first_occ_stats(key, cip, offs, G=60):
    """Vectorised over offsets. Returns F (share) and count of qualifying steps."""
    cip = np.asarray(cip)
    a, b = cip[:-1], cip[1:]
    sel = (b > a) & (b - a <= G)
    a, b = a[sel] - 1, b[sel] - 1                       # 0-based positions within window
    hits = np.zeros(len(offs)); n = len(a)
    for x, y in zip(a, b):
        tgt = key[offs + y]                              # letter at c_{i+1}
        ok = np.ones(len(offs), bool)
        for j in range(x + 1, y):
            ok &= key[offs + j] != tgt
        ok &= tgt < 26
        hits += ok
    return hits / max(n, 1), n

def main(null_texts):
    out = {}
    for name in ("B1", "B2", "B3"):
        cip = np.array(C[name]); cip_in = np.where(cip <= len(doi), cip, 1)
        f_doi, n = first_occ_stats(doi, cip_in, np.array([0]))
        rot = np.concatenate([doi, doi])
        f_rot, _ = first_occ_stats(rot, cip_in, np.arange(25, len(doi) - 25))
        fb = []
        for p in null_texts:
            k = text_key(p)
            offs = np.arange(0, len(k) - len(doi), 7)
            fb.append(first_occ_stats(k, cip_in, offs)[0])
        fb = np.concatenate(fb)
        out[name] = dict(n_steps=int(n), F_doi=float(f_doi[0]),
                         rot=dict(N=len(f_rot), mean=float(f_rot.mean()), sd=float(f_rot.std()), max=float(f_rot.max()),
                                  z=float((f_doi[0] - f_rot.mean()) / f_rot.std())),
                         texts=dict(N=len(fb), mean=float(fb.mean()), sd=float(fb.std()), max=float(fb.max()),
                                    z=float((f_doi[0] - fb.mean()) / fb.std()),
                                    p=(1 + int((fb >= f_doi[0]).sum())) / (1 + len(fb))))
        print(name, json.dumps(out[name]))
    json.dump(out, open(pathlib.Path(__file__).resolve().parent.parent / "results" / "scan_fingerprint_doi.json", "w"), indent=1)


def robust(null_texts):
    """F under all three Declaration numberings x global shifts -30..+30, exact and +-1-tolerant."""
    D = json.load(open(pathlib.Path(__file__).resolve().parent.parent / "data" / "doi_numberings.json"))
    def F_tol(key, cip, off, G=60, tol=1):
        a, b = cip[:-1], cip[1:]; sel = (b > a) & (b - a <= G); a, b = a[sel] - 1 + off, b[sel] - 1 + off; h = 0
        for x, y in zip(a, b):
            if not (0 <= x < len(key) and 0 <= y < len(key)): continue
            ok = False
            for yy in range(y - tol, y + tol + 1):
                if x < yy < len(key) and key[yy] < 26 and key[y] == key[yy] and all(key[j] != key[yy] for j in range(x + 1, yy)): ok = True
            h += ok
        return h / max(len(a), 1)
    out = {}
    for name in ("B3", "B1"):
        cip = np.array(C[name]); cip = np.where(cip <= 1300, cip, 1); rows = []
        for k, w in D.items():
            key = np.array([ord(x[0].lower()) - 97 for x in w], dtype=np.int16)
            pad = np.concatenate([np.full(40, 255, np.int16), key, np.full(40, 255, np.int16)])
            for s in range(-30, 31): rows.append((F_tol(pad, cip, 40 + s, tol=0), F_tol(pad, cip, 40 + s, tol=1), k, s))
        nul = [F_tol(text_key(p), cip, o, tol=1) for p in null_texts for o in range(0, len(text_key(p)) - 1400, 997)]
        best = max(rows, key=lambda r: r[1])
        out[name] = dict(n_variants=len(rows), best_tolerant=dict(F_exact=best[0], F_tol=best[1], numbering=best[2], shift=best[3]),
                         null_tolerant=dict(N=len(nul), mean=float(np.mean(nul)), sd=float(np.std(nul)), max=float(np.max(nul))))
        print(name, out[name])
    json.dump(out, open(pathlib.Path(__file__).resolve().parent.parent / "results" / "scan_fingerprint_doi_robust.json", "w"), indent=1)

if __name__ == "__main__":
    if sys.argv[1] == "--robust": robust(sys.argv[2:])
    else: main(sys.argv[1:])
