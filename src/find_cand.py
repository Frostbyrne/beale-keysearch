"""Locate a reported hit in a re-downloaded text (offsets can shift between text versions) by matching its refined decode prefix."""
import sys, bealelib as bl
path, conv, cname, prefix = sys.argv[1:5]
key = bl.tokenize(open(path, "rb").read(), bl.CONVS.index(conv)); cip = bl.CIPHERS[cname]
n, hits, st = bl.score_tokens(key, cip, K=20)
best = None
for h in hits:
    R, d, ch = bl.refine(key, cip, h["off"]); dec = bl.decode_delta(key, cip, h["off"], d)
    sim = sum(a == b for a, b in zip(dec, prefix))
    if best is None or sim > best[0]: best = (sim, h["off"], R, dec[:40])
print(best[1]); print(best, file=sys.stderr)
