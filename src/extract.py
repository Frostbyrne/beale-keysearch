"""Extract B1/B2/B3 ciphertexts and the pamphlet's numbered DOI from Wikisource page transcriptions
of the 1885 pamphlet 'The Beale Papers' (Page:Beale_Papers.djvu/N)."""
import re, json, sys, pathlib
raw = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
def page(n):
    t = (raw/f"page_{n}.txt").read_text()
    t = re.sub(r"<noinclude>.*?</noinclude>", "", t, flags=re.S)
    return t
def nums_block(t, start_pat):
    i = t.index(start_pat)
    m = re.match(r"[\d,\s]+", t[i:])
    return [int(x) for x in re.findall(r"\d+", m.group(0))]
p20, p21, p22 = page(20), page(21), page(22)
# B2 begins "115, 73"; B1 "71, 194"; B3 "317, 8"
def grab(pages, start):
    txt = "".join(pages)
    i = txt.index(start)
    seg = txt[i:]
    seg = re.split(r"\{\{smaller block/e\}\}|\n\n", seg)[0]
    return [int(x) for x in re.findall(r"\d+", seg)]
b2 = grab([p20], "115, 73, 24")
b1 = grab([p21], "71, 194")
b3 = grab([p22, page(23)], "317, 8, 92")
# DOI pages 17-20
doi = ""
for n in (17, 18, 19, 20):
    t = page(n)
    if n == 17: t = t[t.index("{{smaller block/s}}", t.index("Declaration of Independence]]")):]
    if n == 20: t = t[:t.index("{{smaller block/e}}")]
    doi += t + "\n"
doi = re.sub(r"\{\{dual\|\d+\|([^|}]*)[^}]*\}\}", r"\1", doi)
doi = re.sub(r"\{\{[^{}]*\}\}", " ", doi)
doi = re.sub(r"\{\{[^{}]*\}\}", " ", doi)
doi = re.sub(r"\[\[[^|\]]*\|([^\]]*)\]\]", r"\1", doi)
doi = re.sub(r"<[^>]+>", " ", doi)
json.dump({"B1": b1, "B2": b2, "B3": b3}, open(out/"ciphers_wikisource.json", "w"))
(out/"doi_pamphlet_raw.txt").write_text(doi)
print({k: (len(v), max(v)) for k, v in {"B1": b1, "B2": b2, "B3": b3}.items()})
