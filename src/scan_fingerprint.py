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

if __name__ == "__main__":
    main(sys.argv[1:])
