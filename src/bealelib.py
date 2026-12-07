import ctypes, json, os, numpy as np, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
_lib = ctypes.CDLL(str(HERE / "libengine.so"))
_lib.tokenize.restype = ctypes.c_int
_lib.score_book.restype = ctypes.c_int
NLEV = 4; LEVELS = [150, 300, 600, None]; NBINS = 400
CONVS = ["W1", "W2", "W3", "L"]
M = np.load(ROOT / "data" / "ngram.npz")
Q4 = np.ascontiguousarray(M["q4"], dtype=np.float32); BG = np.ascontiguousarray(M["bg"], dtype=np.float32)
CIPHERS = json.load(open(ROOT / "data" / "ciphers.json")) if (ROOT / "data" / "ciphers.json").exists() \
    else json.load(open(ROOT / "data" / "ciphers_wikisource.json"))
P = ctypes.POINTER
def tokenize(text: bytes, conv: int) -> np.ndarray:
    out = np.empty(len(text) + 1, dtype=np.uint8)
    m = _lib.tokenize(ctypes.c_char_p(text), len(text), conv, out.ctypes.data_as(P(ctypes.c_ubyte)))
    return out[:m].copy()
def score_tokens(key: np.ndarray, cip, K=5, hist=None, cover=None):
    cip = np.ascontiguousarray(cip, dtype=np.int32)
    cover = int(cip.max()) if cover is None else cover
    top = np.zeros(K * 4, dtype=np.float32); stats = np.zeros(NLEV * 3, dtype=np.float64)
    key = np.ascontiguousarray(key, dtype=np.uint8)
    n = _lib.score_book(key.ctypes.data_as(P(ctypes.c_ubyte)), len(key), cip.ctypes.data_as(P(ctypes.c_int)),
                        len(cip), cover, Q4.ctypes.data_as(P(ctypes.c_float)), BG.ctypes.data_as(P(ctypes.c_float)),
                        K, top.ctypes.data_as(P(ctypes.c_float)), stats.ctypes.data_as(P(ctypes.c_double)),
                        hist.ctypes.data_as(P(ctypes.c_longlong)) if hist is not None else None, NBINS, None)
    t = top.reshape(K, 4)
    hits = [dict(z=float(a), off=int(b), lev=int(c), raw=float(d)) for a, b, c, d in t if b >= 0]
    return n, hits, stats.reshape(NLEV, 3)
def decode(key, cip, off):
    return "".join(chr(97 + key[off + c - 1]) if 0 <= off + c - 1 < len(key) and key[off + c - 1] < 26 else "?" for c in cip)
_lib.refine.restype = ctypes.c_double
def refine(key, cip, off, segw=25, maxshift=12, pen=4.0):
    cip = np.ascontiguousarray(cip, dtype=np.int32); key = np.ascontiguousarray(key, dtype=np.uint8)
    nseg = _lib.refine_nseg(int(cip.max()), segw)
    delta = np.zeros(nseg, dtype=np.int32); mean = ctypes.c_double(); ch = ctypes.c_int()
    tot = _lib.refine(key.ctypes.data_as(P(ctypes.c_ubyte)), len(key), cip.ctypes.data_as(P(ctypes.c_int)), len(cip),
                      off, segw, maxshift, ctypes.c_double(pen), Q4.ctypes.data_as(P(ctypes.c_float)),
                      BG.ctypes.data_as(P(ctypes.c_float)), delta.ctypes.data_as(P(ctypes.c_int)), ctypes.byref(mean), ctypes.byref(ch))
    return mean.value, delta, ch.value
def decode_delta(key, cip, off, delta, segw=25):
    out = []
    for c in cip:
        p = off + c - 1 + delta[_lib.seg_of(int(c), segw)]
        out.append(chr(97 + key[p]) if 0 <= p < len(key) and key[p] < 26 else "?")
    return "".join(out)

_lib.fingerprint_book.restype = ctypes.c_int
def fingerprint(key, cip, K=5, G=60, cover=None):
    cip = np.ascontiguousarray(cip, dtype=np.int32); key = np.ascontiguousarray(key, dtype=np.uint8)
    cover = int(cip.max()) if cover is None else cover
    top = np.zeros(K * 4, dtype=np.float32); stats = np.zeros(NLEV * 3, dtype=np.float64); ns = ctypes.c_int()
    n = _lib.fingerprint_book(key.ctypes.data_as(P(ctypes.c_ubyte)), len(key), cip.ctypes.data_as(P(ctypes.c_int)), len(cip),
                              cover, G, K, top.ctypes.data_as(P(ctypes.c_float)), stats.ctypes.data_as(P(ctypes.c_double)), ctypes.byref(ns))
    t = top.reshape(K, 4)
    return n, [dict(z=float(a), off=int(b), lev=int(c), F=float(d)) for a, b, c, d in t if b >= 0], stats.reshape(NLEV, 3), ns.value
