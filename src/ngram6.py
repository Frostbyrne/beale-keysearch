"""Letter n-gram counts (n = 1..6) for the stupid-backoff model used by homsolve6. Output: binary file with,
for each n, int64 count K followed by K uint32 codes (base 26) and K uint32 counts."""
import sys, re, numpy as np
out = sys.argv[1]; txt = []
for f in sys.argv[2:]:
    t = open(f, encoding="utf-8", errors="ignore").read()
    a = t.find("*** START"); b = t.find("*** END")
    if a >= 0: t = t[t.find("\n", a):b if b > a else None]
    txt.append(t)
L = (np.frombuffer(re.sub(r"[^a-z]", "", " ".join(txt).lower()).encode(), dtype=np.uint8) - 97).astype(np.int64)
print("letters", len(L))
with open(out, "wb") as f:
    for n in range(1, 7):
        code = np.zeros(len(L) - n + 1, dtype=np.int64)
        for k in range(n): code = code * 26 + L[k:len(L) - n + 1 + k]
        u, c = np.unique(code, return_counts=True)
        np.array([len(u)], dtype=np.int64).tofile(f); u.astype(np.uint32).tofile(f); c.astype(np.uint32).tofile(f)
        print(n, len(u))
