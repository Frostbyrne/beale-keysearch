"""Synthetic book-cipher generator for power analysis (planted keys).
Encodes held-out English (prose for B1-like, a names/residences list for B3-like) with a book
cipher whose key is a window of a REAL corpus text, mimicking B2's encoder: strong preference for
low word numbers, occasional off-by-one/two errors, and cumulative miscount steps in the
encoder's word numbering (the B2 encoder's documented failure mode)."""
import numpy as np

FIRST = ("john william james thomas george robert charles samuel joseph henry edward david richard benjamin "
         "peter daniel andrew nathaniel jesse isaac jacob abraham moses elijah lewis stephen philip francis "
         "mary elizabeth sarah ann nancy margaret jane susan martha lucy").split()
LAST = ("smith johnson brown jones davis miller wilson moore taylor anderson thomas jackson white harris martin "
        "thompson robinson clark lewis walker hall allen young king wright hill scott green adams baker nelson "
        "carter mitchell roberts turner phillips campbell parker evans edwards collins stewart morris rogers reed "
        "cook morgan bell murphy bailey cooper howard ward cox gray watson brooks kelly sanders price bennett wood "
        "barnes ross henderson coleman jenkins perry powell long patterson hughes flores washington butler").split()
PLACE = ("bedford botetourt campbell amherst lynchburg richmond fincastle franklin pittsylvania albemarle "
         "rockbridge augusta buckingham nelson halifax charlotte henry patrick roanoke montgomery wythe "
         "petersburg norfolk fredericksburg staunton lexington liberty salem stlouis nashville louisville").split()
REL = "wife brother sister father mother son daughter uncle cousin".split()
STATE = "virginia kentucky tennessee missouri northcarolina".split()

def names_text(rng, n):
    out = []
    while sum(map(len, out)) < n:
        out.append(rng.choice(FIRST) + rng.choice(LAST) + rng.choice(PLACE) + rng.choice(["county", ""])
                   + rng.choice(STATE) + rng.choice(REL) + rng.choice(FIRST) + rng.choice(LAST))
    return "".join(out)[:n]

def prose_text(rng, prose, n):
    s = rng.integers(0, len(prose) - n)
    return prose[s:s + n]

def encode(key_tokens, off, plain, nmax, rng, lam=250.0, err=0.04, nsteps_mean=2.0, maxstep=5):
    """Return (numbers, info). key_tokens: array of 0..25/255 for the whole book."""
    win = key_tokens[off:off + nmax]
    pos_by_letter = {}
    for p, l in enumerate(win, start=1):
        if l < 26: pos_by_letter.setdefault(int(l), []).append(p)
    # encoder's miscount: cumulative steps at random true positions
    k = rng.poisson(nsteps_mean)
    steps = sorted((int(rng.integers(1, nmax)), int(rng.choice([-1, 1]) * rng.integers(1, maxstep + 1))) for _ in range(k))
    def enc_count(p):
        return p + sum(s for at, s in steps if p >= at)
    nums = []
    for ch in plain:
        l = ord(ch) - 97
        cands = pos_by_letter.get(l)
        if not cands:
            nums.append(int(rng.integers(1, nmax + 1))); continue
        c = np.array(cands, dtype=float)
        w = np.exp(-c / lam); w /= w.sum()
        p = int(rng.choice(cands, p=w))
        n = enc_count(p)
        if rng.random() < err: n += int(rng.choice([-2, -1, 1, 2]))
        nums.append(max(1, n))
    return nums, {"steps": steps}

def encode_scan(key_tokens, off, n_letters, nmax, rng, reset=0.05, letters="gibberish", prose=None, nsteps_mean=0.0, maxstep=5):
    """Forward-scanning encoder (the hoax model of holarchic 2026, also a plausible genuine encoder): keep a finger
    on the page, move forward to the next word with the wanted initial, occasionally lose your place (jump to a
    random word). Letters: uniform gibberish, or English from `prose`."""
    win = key_tokens[off:off + nmax]
    k = rng.poisson(nsteps_mean)
    steps = sorted((int(rng.integers(1, nmax)), int(rng.choice([-1, 1]) * rng.integers(1, maxstep + 1))) for _ in range(k))
    def enc_count(p): return p + sum(s for at, s in steps if p >= at)
    if letters == "gibberish":
        seq = rng.integers(0, 26, n_letters)
    else:
        s0 = rng.integers(0, len(prose) - n_letters); seq = [ord(c) - 97 for c in prose[s0:s0 + n_letters]]
    p = int(rng.integers(0, nmax)); nums = []
    for L in seq:
        if rng.random() < reset: p = int(rng.integers(0, nmax))
        q = p + 1
        while q < nmax and win[q] != L: q += 1
        if q >= nmax:
            q = 0
            while q < nmax and win[q] != L: q += 1
            if q >= nmax: q = int(rng.integers(0, nmax))
        p = q; nums.append(enc_count(q + 1))
    return nums
