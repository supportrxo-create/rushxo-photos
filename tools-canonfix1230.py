#!/usr/bin/env python3
# canonfix1230: per-site canonical + cannibalisation audit/fix for LT247, LTT, GAT, HLT.
# Within ONE domain only (LT247 and LTT are different companies - never cross-linked).
# 1) Detect same-route duplicate pages (same normalized origin->destination key):
#    weaker (smaller) page gets <link rel="canonical"> to the stronger one and is
#    dropped from sitemap.xml.
# 2) Every other indexable page gets a self-referencing canonical (fix wrong, add missing).
# Usage: python3 canonfix1230.py lt247|ltt|gat|hlt [--apply]
import os, sys, re, json, glob

SITE = sys.argv[1]; APPLY = "--apply" in sys.argv
CFG = {
 "lt247": ("/docker/lutontaxi247/html", "https://lutontaxi247.com", "flat", None),
 "ltt":   ("/docker/lutontaxitransfers/html", "https://lutontaxitransfers.co.uk", "flat", None),
 "gat":   ("/docker/gatwick-airporttaxis/site", "https://gatwick-airporttaxis.com", "dir", "gatwick"),
 "hlt":   ("/docker/heathrowlicensedtaxis/html", "https://heathrowlicensedtaxis.co.uk", "dir", "heathrow"),
}
ROOT, DOM, STYLE, HOME = CFG[SITE]
LOG = f"/root/px/canonfix1230-{SITE}.jsonl"
SKIP_DIRS = ("booking", "api", "assets", "img", "images", "css", "js", "fonts", "go", "intl")
STOP = {"taxi","taxis","transfer","transfers","station","international","the","a"}

def pages():
    out = []
    for p in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
        rel = os.path.relpath(p, ROOT)
        if ".bak" in rel or "booking-logs" in rel: continue
        parts = rel.split(os.sep)
        if any(seg in SKIP_DIRS or seg.endswith("-booking") for seg in parts[:-1]): continue
        if parts[-1] != "index.html" and STYLE == "dir" and len(parts) > 1: pass
        out.append((p, rel))
    return out

def url_for(rel):
    if rel == "index.html": return DOM + "/"
    if rel.endswith("/index.html"): return DOM + "/" + rel[:-10]  # keep trailing slash
    return DOM + "/" + rel

def slug_of(rel):
    s = rel[:-11] if rel.endswith("/index.html") else (rel[:-5] if rel.endswith(".html") else rel)
    return s.strip("/")

def normkey(slug):
    s = slug.lower().replace("the-o2-arena", "o2-arena").replace("upon-thames", "")
    if HOME: s = s.replace(HOME + "-airport", HOME)
    if "-to-" not in s: return None
    a, _, b = s.partition("-to-")
    def n(x):
        toks = [t for t in x.split("-") if t and t not in STOP]
        return "-".join(toks)
    na, nb = n(a), n(b)
    if not na or not nb: return None
    return na + ">" + nb

def canon_norm(u):
    return u.rstrip("/").replace("www.", "").removesuffix(".html") if hasattr(str, "removesuffix") else u

allp = pages()
info = {}
for p, rel in allp:
    try: s = open(p, encoding="utf-8", errors="surrogateescape").read()
    except Exception: continue
    if "Redirecting" in s[:600]: continue
    if re.search(r'<meta[^>]+noindex', s[:3000]): continue
    info[rel] = (p, os.path.getsize(p))

groups = {}
for rel in info:
    k = normkey(slug_of(rel))
    if k: groups.setdefault(k, []).append(rel)

dups = {k: sorted(v, key=lambda r: -info[r][1]) for k, v in groups.items() if len(v) > 1}

rows = []; fixed_wrong = added = losers = 0
loser_urls = set()
canon_map = {}
for k, v in dups.items():
    winner = v[0]
    for loser in v[1:]:
        canon_map[loser] = url_for(winner)
        loser_urls.add(url_for(loser))

for rel, (p, sz) in info.items():
    s = open(p, encoding="utf-8", errors="surrogateescape").read()
    target = canon_map.get(rel, url_for(rel))
    m = re.search(r'<link\s+rel="canonical"\s+href="([^"]*)"\s*/?>', s)
    action = None
    if m:
        cur = m.group(1)
        same = canon_norm(cur) == canon_norm(target)
        if not same:
            if rel in canon_map:
                s = s[:m.start(1)] + target + s[m.end(1):]
                action = "canon-to-winner"; losers += 1
            else:
                # deliberate cross-page canonical? leave it if its target exists on this site
                path = cur.replace(DOM, "").replace("https://www." + DOM.split("//")[1], "").lstrip("/")
                cand = [os.path.join(ROOT, path.rstrip("/"), "index.html"),
                        os.path.join(ROOT, path.rstrip("/") + ".html"),
                        os.path.join(ROOT, path)]
                if cur.startswith(DOM.split("//")[1], 8) or DOM in cur:
                    if any(os.path.isfile(c) for c in cand):
                        action = None  # intentional, keep
                    else:
                        s = s[:m.start(1)] + target + s[m.end(1):]
                        action = "fixed-broken"; fixed_wrong += 1
                else:
                    s = s[:m.start(1)] + target + s[m.end(1):]
                    action = "fixed-offsite"; fixed_wrong += 1
    else:
        i = s.find("</head>")
        if i != -1:
            s = s[:i] + f'<link rel="canonical" href="{target}"/>' + s[i:]
            action = ("canon-to-winner" if rel in canon_map else "added")
            added += 1 if rel not in canon_map else 0
            losers += 1 if rel in canon_map else 0
    if action:
        if APPLY: open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
        rows.append({"f": rel, "act": action, "to": target})

# sitemap: drop loser URLs
sm = os.path.join(ROOT, "sitemap.xml")
sm_removed = 0
if loser_urls and os.path.isfile(sm):
    t = open(sm, encoding="utf-8", errors="surrogateescape").read()
    for u in loser_urls:
        for cand in {u, u.rstrip("/"), u.rstrip("/") + "/", u + ".html" if not u.endswith("/") else u}:
            pat = re.compile(r"<url>\s*<loc>" + re.escape(cand) + r"</loc>.*?</url>\s*", re.S)
            t2 = pat.sub("", t)
            if t2 != t: sm_removed += 1; t = t2; break
    if APPLY and sm_removed: open(sm, "w", encoding="utf-8", errors="surrogateescape").write(t)

if APPLY:
    with open(LOG, "a") as fh:
        for r in rows: fh.write(json.dumps(r) + "\n")

print(("APPLY" if APPLY else "DRY"), SITE, "pages", len(info), "dup-groups", len(dups),
      "losers-canonicalised", losers, "wrong-canon-fixed", fixed_wrong, "canon-added", added,
      "sitemap-removed", sm_removed)
for k, v in list(dups.items())[:10]:
    print("  DUP", k, "->", v)
