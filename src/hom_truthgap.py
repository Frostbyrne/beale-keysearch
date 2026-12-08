"""For each synthetic cipher (known plaintext) and for B2: compare the solver's best per-letter 6-gram score with the
score of the TRUE plaintext. found > true means the objective itself prefers a wrong solution (an information limit,
not a search failure)."""
import numpy as np, json, math, glob, os, sys, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
H = {}
with open(R / "data" / "ngram6.bin", "rb") as f:
    for n in range(1, 7):
        K = int(np.fromfile(f, dtype=np.int64, count=1)[0]); k = np.fromfile(f, dtype=np.uint32, count=K); v = np.fromfile(f, dtype=np.uint32, count=K)
        H[n] = dict(zip(k.tolist(), v.tolist()))
N = sum(H[1].values())
def sb(x, i):
    pen = 0
    for n in range(min(i + 1, 6), 1, -1):
        code = 0
        for k in range(i - n + 1, i + 1): code = code * 26 + x[k]
        c = H[n].get(code, 0)
        if c: return pen + math.log(c / H[n - 1][code // 26])
        pen += math.log(0.4)
    return pen + math.log(H[1].get(x[i], 0) / N + 1e-9)
truth = json.load(open(R / "hom" / "truth.json"))
C = json.load(open(R / "data" / "ciphers.json")); D = json.load(open(R / "data" / "doi_numberings.json"))["pamphlet"]
truth["B2"] = "".join(D[n - 1][0].lower() if n <= len(D) else "a" for n in C["B2"])
best = {}
for p in glob.glob(sys.argv[1] + "/**/*.out", recursive=True):
    name = os.path.basename(p).rsplit("_s", 1)[0]; parts = open(p).read().split()
    if name in truth and len(parts) >= 5 and (name not in best or float(parts[2]) > best[name][0]): best[name] = (float(parts[2]), float(parts[3]), parts[4])
out = {}
for name, (S, qf, dec) in sorted(best.items()):
    x = [min(25, max(0, ord(ch) - 97)) for ch in truth[name]]
    qt = sum(sb(x, i) for i in range(3, len(x))) / (len(x) - 3)
    acc = sum(a == b for a, b in zip(dec, truth[name])) / len(dec)
    out[name] = dict(n=len(x), symbols=len(set(open(R / "hom" / f"{name}.txt").read().split())), found_q=qf, true_q=round(qt, 4), accuracy=round(acc, 3), objective_prefers_wrong=qf > qt)
    print(name, out[name])
json.dump(out, open(R / "results" / "homsolve_truthgap.json", "w"), indent=1)
