"""Build letter n-gram log-prob tables (a-z only, spaces removed, as in B2's plaintext).
Outputs float32 arrays: q4[26^4] = log P(d|abc), bg[26] = log P(word-initial letter)."""
import sys, re, glob, numpy as np
files = sys.argv[2:]; out = sys.argv[1]
txt = []
for f in files:
    t = open(f, encoding="utf-8", errors="ignore").read()
    a = t.find("*** START"); b = t.find("*** END")
    if a >= 0: t = t[t.find("\n", a):b if b > a else None]
    txt.append(t)
t = " ".join(txt).lower()
letters = np.frombuffer(re.sub(r"[^a-z]", "", t).encode(), dtype=np.uint8) - 97
inits = np.array([ord(w[0]) - 97 for w in re.findall(r"[a-z][a-z']*", t)])
print("letters", len(letters), "words", len(inits))
idx = ((letters[:-3].astype(np.int64) * 26 + letters[1:-2]) * 26 + letters[2:-1]) * 26 + letters[3:]
c4 = np.bincount(idx, minlength=26**4).astype(np.float64).reshape(26**3, 26) + 0.01
q4 = np.log(c4 / c4.sum(1, keepdims=True)).astype(np.float32).ravel()
bgc = np.bincount(inits, minlength=26) + 1.0
bg = np.log(bgc / bgc.sum()).astype(np.float32)
uc = np.bincount(letters, minlength=26) + 1.0
uni = np.log(uc / uc.sum()).astype(np.float32)
np.savez(out, q4=q4, bg=bg, uni=uni)
