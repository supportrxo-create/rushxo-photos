#!/usr/bin/env python3
# lowimp1230b: DeepSeek-reviewed title/meta retargeting for GAT + HLT pages with
# <5 impressions/week, plus self-canonical repair on each touched page.
# Usage: python3 lowimp1230b.py gat|hlt [--apply]   (expects gat_fix.json / hlt_fix.json beside it)
import os, sys, re, json

SITE = sys.argv[1]
APPLY = "--apply" in sys.argv
CFG = {
  "gat": ("/docker/gatwick-airporttaxis/site", "https://gatwick-airporttaxis.com"),
  "hlt": ("/docker/heathrowlicensedtaxis/html", "https://heathrowlicensedtaxis.co.uk"),
}
ROOT, DOM = CFG[SITE]
R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), SITE + "_fix.json")))
LOG = f"/root/px/lowimp1230-{SITE}.jsonl"

def attr(x): return x.replace("&", "&amp;").replace('"', "&quot;")

def set_meta(s, title, meta):
    s = re.sub(r"<title>[^<]*</title>", "<title>" + title.replace("&", "&amp;") + "</title>", s, count=1)
    s = re.sub(r'(<meta\s+name="description"\s+content=")[^"]*(")', lambda m: m.group(1) + attr(meta) + m.group(2), s, count=1)
    s = re.sub(r'(<meta\s+content=")[^"]*("\s+name="description")', lambda m: m.group(1) + attr(meta) + m.group(2), s, count=1)
    s = re.sub(r'(<meta\s+property="og:title"\s+content=")[^"]*(")', lambda m: m.group(1) + attr(title) + m.group(2), s, count=1)
    s = re.sub(r'(<meta\s+property="og:description"\s+content=")[^"]*(")', lambda m: m.group(1) + attr(meta) + m.group(2), s, count=1)
    s = re.sub(r'(<meta\s+name="twitter:title"\s+content=")[^"]*(")', lambda m: m.group(1) + attr(title) + m.group(2), s, count=1)
    s = re.sub(r'(<meta\s+name="twitter:description"\s+content=")[^"]*(")', lambda m: m.group(1) + attr(meta) + m.group(2), s, count=1)
    return s

def fix_canonical(s, url):
    m = re.search(r'<link\s+rel="canonical"\s+href="([^"]*)"\s*/?>', s)
    if m:
        if m.group(1) != url:
            s = s[:m.start(1)] + url + s[m.end(1):]
            return s, "fixed"
        return s, "ok"
    i = s.find("</head>")
    if i == -1:
        return s, "nohead"
    return s[:i] + f'<link rel="canonical" href="{url}"/>' + s[i:], "added"

done = miss = can_fixed = can_added = 0
rows = []
for slug, (t, m) in R.items():
    if slug.endswith(".html"):
        p = os.path.join(ROOT, slug); url = f"{DOM}/{slug}"
    else:
        p = os.path.join(ROOT, slug, "index.html"); url = f"{DOM}/{slug}/"
    if not os.path.isfile(p):
        miss += 1; print("MISSING", slug); continue
    s = open(p, encoding="utf-8", errors="surrogateescape").read()
    o = s
    old_t = (re.search(r"<title>([^<]*)</title>", s) or [None, ""])[1]
    s = set_meta(s, t, m)
    s, cstat = fix_canonical(s, url)
    if cstat == "fixed": can_fixed += 1
    if cstat == "added": can_added += 1
    if s != o:
        if APPLY:
            open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
        done += 1
        rows.append({"f": slug, "old": old_t, "new": t, "canon": cstat})
if APPLY:
    with open(LOG, "a") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
print("APPLY" if APPLY else "DRY", SITE, "changed", done, "missing", miss,
      "canon-fixed", can_fixed, "canon-added", can_added, "of", len(R))
