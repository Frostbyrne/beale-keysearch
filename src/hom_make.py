"""Generate solver test ciphers: real B1/B3, shuffled controls, and synthetic book ciphers with known plaintext
(B2-like encoder over windows of held-out books), matched in length. Writes hom/<name>.txt plus hom/truth.json."""
import json, sys, re, numpy as np, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plant
R = pathlib.Path(__file__).resolve().parent.parent
C = json.load(open(R / "data" / "ciphers.json")); out = R / "hom"; out.mkdir(exist_ok=True)
prose = open(R / "data" / "plant_prose.txt").read()
def words(p):
    t = open(p, encoding="utf-8", errors="ignore").read()
    return np.array([ord(w[0].lower()) - 97 for w in re.findall(r"[A-Za-z][A-Za-z']*", t)], dtype=np.uint8)
keys = [words(p) for p in sorted((R / "raw" / "ngram_train").glob("*.txt"))[:6]]
truth = {}
for k in ("B1", "B2", "B3"): (out / f"{k}.txt").write_text(" ".join(map(str, C[k])))
rng = np.random.default_rng(1)
for i in range(5):
    for k in ("B1", "B3"):
        a = np.array(C[k]); rng.shuffle(a); (out / f"{k}shuf{i}.txt").write_text(" ".join(map(str, a)))
for i in range(10):
    for kind, nmax, plen in (("synB1", 2906, 520), ("synB3", 975, 618)):
        key = keys[i % len(keys)]; off = int(rng.integers(0, len(key) - nmax))
        pt = plant.prose_text(rng, prose, plen) if kind == "synB1" else plant.names_text(rng, plen)
        nums, _ = plant.encode(key, off, pt, nmax, rng, nsteps_mean=0.0, err=0.0)
        name = f"{kind}_{i}"; (out / f"{name}.txt").write_text(" ".join(map(str, nums))); truth[name] = pt
json.dump(truth, open(out / "truth.json", "w"))
print(len(list(out.glob("*.txt"))), "cipher files")
