"""Tokenise the pamphlet DOI into numbered words.
numbering 'plain'   : consecutive count, hyphenated words = 1 word
numbering 'hyphen2' : hyphenated words split
numbering 'pamphlet': resync to the printed (N) markers (word after marker N is N+1), hyphens split"""
import re, json, sys
t = open(sys.argv[1]).read().replace("’", "'")
toks = re.findall(r"\(\d+\)|[A-Za-z][A-Za-z'\-]*", t)
out = {}
plain = [w for w in toks if not w.startswith("(")]
out["plain"] = plain
h2 = [p for w in plain for p in w.split("-") if p]
out["hyphen2"] = h2
pam = {}; n = 0
for tk in toks:
    if tk.startswith("("): n = int(tk[1:-1]); continue
    for p in [x for x in tk.split("-") if x]:
        n += 1; pam[n] = p
out["pamphlet"] = [pam.get(i, "?") for i in range(1, max(pam) + 1)]
for k, v in out.items(): print(k, len(v))
json.dump(out, open(sys.argv[2], "w"))
