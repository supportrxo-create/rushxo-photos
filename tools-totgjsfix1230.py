#!/usr/bin/env python3
# totgjsfix1230: repair JS broken by the wa.me->booking href replacement, and add a
# floating Book Now button on TOTG pages that lack one.
# - In inline JS, `href="https://wa.me/"+...` had become
#   `href="/taxionthego-booking/" data-wa="1"+...` -> SyntaxError, which killed the
#   whole script block (incl. the Google Maps/Places loader on the booking page).
#   Restore `"https://wa.me/"` ONLY where the broken fragment is followed by a JS
#   operator (+ ; , ) ]), never where it is a real HTML attribute pair.
# - Add <a id="totgbook1230"> fixed Book Now pill before </body> on content pages.
# Usage: python3 totgjsfix1230.py [--apply]
import os, re, sys, json, time

ROOT = "/var/www/taxionthego.co.uk"
APPLY = "--apply" in sys.argv
LOG = "/root/px/totgjsfix1230.jsonl"
BROKEN = re.compile(r'"/taxionthego-booking/" data-wa="1"(?=\s*[+;,)\]])')
SNIP = ('<a href="/taxionthego-booking/" id="totgbook1230" data-nosnippet '
        'style="position:fixed;left:18px;bottom:74px;z-index:9998;background:#e8b740;'
        'color:#111;font:700 14px/1 Inter,system-ui,sans-serif;padding:13px 20px;'
        'border-radius:999px;box-shadow:0 4px 14px rgba(0,0,0,.35);text-decoration:none">'
        'Book Now</a>')

fixed = btn = skipped = 0
rows = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in ("booking-logs", "go")]
    for fn in filenames:
        ext = os.path.splitext(fn)[1]
        if ext not in (".html", ".js", ".php"):
            continue
        if ".bak" in fn:
            continue
        p = os.path.join(dirpath, fn)
        try:
            s = open(p, encoding="utf-8", errors="surrogateescape").read()
        except Exception:
            skipped += 1
            continue
        o = s
        n_js = len(BROKEN.findall(s))
        if n_js:
            s = BROKEN.sub('"https://wa.me/"', s)
        add_btn = (ext == ".html" and "/taxionthego-booking/" not in dirpath
                   and "/api" not in dirpath
                   and "totgbook1230" not in s and "</body>" in s)
        if add_btn:
            i = s.rfind("</body>")
            s = s[:i] + SNIP + s[i:]
        if s != o:
            if APPLY:
                open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
            fixed += 1 if n_js else 0
            btn += 1 if add_btn else 0
            rows.append({"f": p.replace(ROOT, ""), "js": n_js, "btn": bool(add_btn)})

if APPLY:
    with open(LOG, "a") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
print("APPLY" if APPLY else "DRY", "js-fixed-files", fixed, "btn-added", btn,
      "skipped", skipped, "total-changed", len(rows))
