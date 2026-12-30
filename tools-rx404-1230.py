#!/usr/bin/env python3
# rx404-1230: read-only. For each Rushxo URL Google saw as 404, get the live status now
# (via the origin container, bypassing Cloudflare) and look for a close live page on disk.
import os, re, subprocess, json, collections, difflib

ROOT = "/var/www/rushxo.co.uk"
urls = [l.strip() for l in open("/root/px/rx404-1230.txt") if l.strip()]
urls = list(dict.fromkeys(urls))
pages = sorted(f[:-5] for f in os.listdir(ROOT) if f.endswith(".html"))
pset = set(pages)

def live(u):
    p = u.split("rushxo.co.uk", 1)[1]
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{redirect_url}", "-A", "Mozilla/5.0",
                        "https://rushxo.co.uk" + p + ("&" if "?" in p else "?") + "nc=1230"], capture_output=True, text=True, timeout=20)
    return r.stdout.strip()

def guess(slug):
    s = slug.replace(".html", "").strip("/").split("/")[-1]
    cands = [s, s + "-taxi", s.replace("-taxi", ""), re.sub(r"-[a-z]{1,2}\d+[a-z]?(-|$)", r"\1", s)]
    for c in cands:
        if c in pset: return c, 1.0
    m = difflib.get_close_matches(s, pages, n=1, cutoff=0.86)
    return (m[0], round(difflib.SequenceMatcher(None, s, m[0]).ratio(), 2)) if m else (None, 0)

out = []; st = collections.Counter()
for u in urls:
    code = live(u)
    c = code.split()[0]
    st[c] += 1
    rec = {"u": u, "now": code}
    if c in ("404",):
        g, sc = guess(u.split("rushxo.co.uk", 1)[1])
        rec["match"] = g; rec["score"] = sc
    out.append(rec)
json.dump(out, open("/root/px/rx404-1230.json", "w"), indent=0)
print("status now:", dict(st))
m = [r for r in out if r.get("match")]
print("still 404 with a close live page:", len(m))
for r in m[:25]: print(" ", r["score"], r["u"].split(".uk")[1], "->", r["match"])
print("still 404, no match:", sum(1 for r in out if r["now"].startswith("404") and not r.get("match")))
