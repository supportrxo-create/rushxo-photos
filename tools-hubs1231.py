#!/usr/bin/env python3
# hubs1231 phase 1: link-graph analysis for rushxo + totg.
# Outputs: existing hub candidates, URL groups, orphans (no inbound link), dead internal links.
import os, re, sys, glob, json, collections

SITE = sys.argv[1]
CFG = {
 "rxo":  ("/var/www/rushxo.co.uk", "https://rushxo.co.uk"),
 "totg": ("/var/www/taxionthego.co.uk", "https://taxionthego.co.uk"),
}
ROOT, DOM = CFG[SITE]
SKIP = re.compile(r'booking-logs|/api/|/assets/|/img/|/images/|/css/|/js/|/go/|\.bak|-booking/')
HREF = re.compile(r'href="(/[^"#?]*|https?://[^"#?]*)[#?]?[^"]*"')

pages = {}
for p in glob.glob(ROOT + "/**/*.html", recursive=True):
    rel = os.path.relpath(p, ROOT)
    if SKIP.search("/" + rel): continue
    pages[rel] = p

def resolve(path):
    # map a site-absolute path to a file rel, honouring .html strip + dir + europe/airports rewrites
    path = path.strip("/")
    if path == "": return "index.html"
    cands = [path, path + ".html", path + "/index.html"]
    if not path.endswith(".html"):
        cands += ["europe/" + path + ".html", "airports/" + path + ".html"]
    else:
        cands += ["europe/" + path, "airports/" + path]
    for c in cands:
        if c in pages: return c
    return None

inbound = collections.Counter()
dead = collections.Counter()   # per target
dead_src = collections.Counter()
nlinks = 0
for rel, p in pages.items():
    try: s = open(p, encoding="utf-8", errors="surrogateescape").read()
    except Exception: continue
    for m in HREF.finditer(s):
        h = m.group(1)
        if h.startswith("http"):
            if DOM not in h: continue
            h = h.split(DOM, 1)[1] or "/"
        if re.search(r'\.(css|js|png|jpg|jpeg|webp|svg|ico|xml|txt|pdf|webmanifest)$', h): continue
        if SKIP.search(h + "/"): continue
        t = resolve(h)
        nlinks += 1
        if t: inbound[t] += 1
        else:
            dead[h] += 1; dead_src[rel] += 1

orphans = [r for r in pages if inbound[r] == 0 and r != "index.html"]

def group(rel):
    s = rel.lower()
    if SITE == "totg" and "dartford" in s: return "dartford"
    if s.startswith("europe/") or s.startswith("blog/") or s.startswith("cities/") or s.startswith("routes/"): return s.split("/")[0]
    if re.search(r'(heathrow|gatwick|stansted|luton|london-city|southend)', s) and "-to-" in s: return "airport-routes"
    if re.search(r'cruise|dover|southampton|portsmouth|harwich|tilbury', s): return "cruise"
    if re.search(r'station|st-pancras|euston|kings-cross|king-s-cross|paddington|waterloo|victoria|liverpool-street|london-bridge', s): return "stations"
    if re.search(r'stadium|arena|-o2-|wembley|ascot|excel|racecourse|warner-bros', s): return "events"
    if "-to-" in s: return "city-to-city"
    return "other"

g = collections.Counter(group(r) for r in pages)
og = collections.Counter(group(r) for r in orphans)

print(SITE, "pages:", len(pages), "links:", nlinks)
print("GROUPS:", dict(g.most_common()))
print("ORPHANS:", len(orphans), "by group:", dict(og.most_common()))
for r in orphans[:15]: print("  ORPH", r)
print("DEAD-LINK targets:", len(dead), "total refs:", sum(dead.values()))
for t, c in dead.most_common(15): print("  DEAD", c, t)
hubs = [r for r in pages if re.search(r'hub|areas|destinations|routes\.html|airports\.html|services\.html|coverage', r)]
print("HUB-LIKE PAGES:", hubs[:20])
json.dump({"orphans": orphans, "dead": {k: v for k, v in dead.most_common()}},
          open(f"/root/px/hubs1231-{SITE}.json", "w"))
