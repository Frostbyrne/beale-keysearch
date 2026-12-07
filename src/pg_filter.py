"""Select Gutenberg English texts plausibly available 1820-1885: at least one author with a
known birth year <= 1860 (or death <= 1885), or no dated author at all (over-inclusive)."""
import csv, re, sys, json
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
keep = {}; stats = {"dated_keep": 0, "undated_keep": 0, "dated_drop": 0}
for r in rows:
    if r["Type"] != "Text" or "en" not in r["Language"].split("; "): continue
    yrs = re.findall(r"(\d{3,4})\??-(\d{3,4})?\??|(\d{3,4}) BCE|-(\d{4})", r["Authors"])
    births = [int(a) for a, b, c, d in yrs if a]
    deaths = [int(b) for a, b, c, d in yrs if b] + [int(d) for a, b, c, d in yrs if d]
    bce = [1 for a, b, c, d in yrs if c]
    if births or deaths or bce:
        ok = bce or (births and min(births) <= 1860) or (deaths and min(deaths) <= 1885)
        stats["dated_keep" if ok else "dated_drop"] += 1
        if ok: keep[r["Text#"]] = r["Title"][:80]
    else:
        stats["undated_keep"] += 1; keep[r["Text#"]] = r["Title"][:80]
print(stats, len(keep))
json.dump(keep, open(sys.argv[2], "w"))
