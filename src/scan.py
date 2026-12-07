"""Scan one corpus shard for Beale B1/B3 key texts.

For every book: four numbering conventions (W1 hyphen-joined words, W2 hyphen-split words,
W3 all whitespace tokens, L letter index) x ciphers {B1, B3, B1shuf, B3shuf}. Stage 1 scores
every start offset (C engine); the top-K offsets are refined with the drift-tolerant stage 2;
NREF random offsets are refined too, giving a per-book null for the refined statistic.
Planted-key power tests run on a deterministic 1-in-PLANT_EVERY subset of books.

usage: scan.py SOURCE PARQUET OUT_PREFIX [--max-books N] [--procs P]
SOURCE: gutenberg | loc
"""
import argparse, gzip, hashlib, json, os, re, sys, time, zlib
import multiprocessing as mp
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bealelib as bl
import plant

K = 5; NREF = 6; SHUF_EVERY = 10; PLANT_EVERY = int(os.environ.get("BEALE_PLANT_EVERY", 20)); YEAR_MAX = int(os.environ.get("BEALE_YEAR_MAX", 1885))
ROOT = bl.ROOT
B = bl.CIPHERS
def shuffled(name, seed):
    r = np.random.default_rng(seed); a = np.array(B[name]); r.shuffle(a); return a.tolist()
CIPH = {"B1": B["B1"], "B3": B["B3"], "B1shuf": shuffled("B1", 101), "B3shuf": shuffled("B3", 103)}
PROSE = open(ROOT / "data" / "plant_prose.txt").read()
PG_KEEP = None
IDS = None
SEEN = set()

START_RE = re.compile(r"\*{3} ?START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n", re.I)
END_RE = re.compile(r"\*{3} ?END OF (?:THE|THIS) PROJECT GUTENBERG", re.I)
def strip_pg(t):
    """Keep the body between the main START/END markers. Never fall back to the license section."""
    m = START_RE.search(t)
    if m: t = t[m.end():]
    e = END_RE.search(t)
    if e: t = t[:e.start()]
    else:
        k = t.find("*** START: FULL LICENSE")
        if k >= 0: t = t[:k]
    return t

def iter_books(source, path):
    import pyarrow.parquet as pq
    global PG_KEEP
    pf = pq.ParquetFile(path)
    if source == "gutenberg":
        PG_KEEP = PG_KEEP or json.load(open(ROOT / "data" / "pg_keep.json"))
        for batch in pf.iter_batches(batch_size=64, columns=["id", "text"]):
            for i, t in zip(batch.column("id").to_pylist(), batch.column("text").to_pylist()):
                sid = str(i).split("-")[0]
                if sid not in PG_KEEP or sid in SEEN: continue
                SEEN.add(sid)
                if t.startswith('"') and "\\n" in t[:2000]:
                    t = t.strip('"').replace("\\r", "").replace("\\n", "\n")
                yield {"src": "pg", "id": sid, "title": PG_KEEP[sid], "year": None}, strip_pg(t)
    elif source == "loc":
        for batch in pf.iter_batches(batch_size=32, columns=["lccn", "title", "year", "text"]):
            d = batch.to_pydict()
            for i in range(len(d["lccn"])):
                y = d["year"][i]
                if y is not None and y > YEAR_MAX: continue
                yield {"src": "loc", "id": d["lccn"][i], "title": (d["title"][i] or "")[:80], "year": y}, d["text"][i] or ""
    elif source == "news":
        for batch in pf.iter_batches(batch_size=256, columns=["id", "date", "file_name", "text"]):
            d = batch.to_pydict()
            for i in range(len(d["id"])):
                dt = str(d["date"][i] or "")[:4]
                y = int(dt) if dt.isdigit() else None
                if y is None or y > YEAR_MAX or y < 1780: continue
                yield {"src": "news", "id": d["file_name"][i], "title": d["id"][i], "year": y}, d["text"][i] or ""
    elif source == "bl":
        cols = ["record_id", "date", "title", "text", "pg", "Language_1"]
        cur, pages, meta = None, [], None
        def flush():
            if cur is None or not pages: return None
            pages.sort()
            return meta, "\n".join(t for _, t in pages)
        for batch in pf.iter_batches(batch_size=2048, columns=cols):
            d = batch.to_pydict()
            for i in range(len(d["record_id"])):
                rid = d["record_id"][i]
                if rid != cur:
                    out = flush()
                    if out: yield out
                    cur, pages = rid, []
                    dt = str(d["date"][i] or "")[:4]
                    y = int(dt) if dt.isdigit() else None
                    ok = (d["Language_1"][i] == "English") and y is not None and 1600 <= y <= YEAR_MAX
                    meta = {"src": "bl", "id": rid, "title": (d["title"][i] or "")[:80], "year": y} if ok else None
                if meta is None: continue
                try: pg = int(d["pg"][i])
                except Exception: pg = 0
                pages.append((pg, d["text"][i] or ""))
        out = flush()
        if out: yield out
    else:
        raise ValueError(source)

MODE = "full"

def fp_part(raw, rng, seed, rec):
    """Forward-scan fingerprint search (PREREG addendum A) + planted scanning encoders for power."""
    rec["fp"] = {}; rec["fp_plant"] = []
    for conv in range(4):
        key = bl.tokenize(raw, conv)
        for cname, cip in CIPH.items():
            if len(key) < max(cip) + 50: continue
            if cname.endswith("shuf") and seed % SHUF_EVERY != 0: continue
            n, hits, st, ns = bl.fingerprint(key, cip, K=K)
            rec["fp"][f"{bl.CONVS[conv]}:{cname}"] = dict(n=n, ns=ns, mean=[round(float(x), 4) for x in st[:, 0]],
                sd=[round(float(x), 4) for x in st[:, 1]], maxz=[round(float(x), 3) for x in st[:, 2]],
                hits=[[round(h["z"], 3), h["off"], h["lev"], round(h["F"], 4)] for h in hits])
    if seed % PLANT_EVERY == 0:
        key = bl.tokenize(raw, 0)
        for kind, nmax, plen in (("B1scan", 2906, 520), ("B3scan", 975, 618)):
            if len(key) < nmax + 100: continue
            off = int(rng.integers(0, len(key) - nmax))
            reset = float(rng.choice([0.01, 0.1, 0.3, 0.65]))
            nums = plant.encode_scan(key, off, plen, nmax, rng, reset=reset, nsteps_mean=2.0)
            n, hits, st, ns = bl.fingerprint(key, nums, K=K)
            h = hits[0]
            rec["fp_plant"].append(dict(kind=kind, reset=reset, off=off, found=h["off"], z=round(h["z"], 3), F=round(h["F"], 4),
                                        hit=abs(h["off"] - off) <= 12))

def process(args):
    meta, text = args
    t0 = time.time()
    raw = text.encode("utf-8", "ignore")
    seed = zlib.crc32(meta["id"].encode())
    rng = np.random.default_rng(seed)
    rec = dict(meta); rec["res"] = {}; rec["plant"] = []
    rec["h"] = hashlib.sha1(raw).hexdigest()[:16]
    hists = {}
    fp_part(raw, rng, seed, rec)
    if MODE == "fp":
        rec["sec"] = round(time.time() - t0, 2)
        return rec, hists
    for conv in range(4):
        key = bl.tokenize(raw, conv)
        rec.setdefault("ntok", []).append(int(len(key)))
        for cname, cip in CIPH.items():
            if len(key) < max(cip) + 50: continue
            if cname.endswith("shuf") and seed % SHUF_EVERY != 0: continue
            h = np.zeros(bl.NLEV * bl.NBINS, dtype=np.int64)
            n, hits, st = bl.score_tokens(key, cip, K=K, hist=h)
            hists[(conv, cname)] = h
            out = []
            for ht in hits:
                R, delta, ch = bl.refine(key, cip, ht["off"])
                out.append([round(ht["z"], 3), ht["off"], ht["lev"], round(R, 4), ch,
                            bl.decode_delta(key, cip, ht["off"], delta)[:60]])
            nullR = []
            for _ in range(NREF):
                o = int(rng.integers(0, n))
                nullR.append(round(bl.refine(key, cip, o)[0], 4))
            rec["res"][f"{bl.CONVS[conv]}:{cname}"] = dict(n=n, maxz=[round(float(x), 3) for x in st[:, 2]],
                                                         hits=out, nullR=nullR)
    # planted-key power test (W1 tokens, recovered under W1)
    if seed % PLANT_EVERY == 0:
        key = bl.tokenize(raw, 0)
        for kind, nmax, plen in (("B1like", 2906, 520), ("B3like", 975, 618)):
            if len(key) < nmax + 100: continue
            off = int(rng.integers(0, len(key) - nmax))
            pt = plant.prose_text(rng, PROSE, plen) if kind == "B1like" else plant.names_text(rng, plen)
            nums, info = plant.encode(key, off, pt, nmax, rng)
            n, hits, st = bl.score_tokens(key, nums, K=K)
            best = None
            for ht in hits:
                R, delta, ch = bl.refine(key, nums, ht["off"])
                if best is None or R > best[1]: best = (ht["off"], R, ht["z"])
            nullR = [bl.refine(key, nums, int(rng.integers(0, n)))[0] for _ in range(NREF)]
            rec["plant"].append(dict(kind=kind, off=off, steps=len(info["steps"]), found_off=best[0],
                                     R=round(best[1], 4), z1=round(best[2], 3),
                                     hit=abs(best[0] - off) <= 12, nullR=[round(x, 4) for x in nullR]))
    rec["sec"] = round(time.time() - t0, 2)
    return rec, hists

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source"); ap.add_argument("parquet"); ap.add_argument("out")
    ap.add_argument("--max-books", type=int, default=0); ap.add_argument("--procs", type=int, default=os.cpu_count())
    ap.add_argument("--part", type=int, default=0); ap.add_argument("--nparts", type=int, default=1)
    ap.add_argument("--ids", default="")
    ap.add_argument("--mode", default="full", choices=["full", "fp"])
    a = ap.parse_args()
    global IDS, MODE
    MODE = a.mode
    IDS = set(json.load(open(a.ids))) if a.ids else None
    H = {}
    nb = 0; t0 = time.time()
    def gen():
        for i, x in enumerate(iter_books(a.source, a.parquet)):
            if a.max_books and i >= a.max_books: break
            if i % a.nparts != a.part: continue
            if IDS is not None and x[0]["id"] not in IDS: continue
            yield x
    with gzip.open(a.out + ".jsonl.gz", "wt") as f, mp.Pool(a.procs) as pool:
        for rec, hists in pool.imap_unordered(process, gen(), chunksize=1):
            f.write(json.dumps(rec) + "\n"); nb += 1
            for k, v in hists.items():
                kk = f"{bl.CONVS[k[0]]}:{k[1]}"
                H[kk] = H.get(kk, 0) + v
            if nb % 50 == 0: print(f"{nb} books {time.time()-t0:.0f}s", flush=True)
    np.savez_compressed(a.out + "_hist.npz", **{k: v for k, v in H.items()})
    print(f"done {nb} books in {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
