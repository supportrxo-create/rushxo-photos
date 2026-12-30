#!/usr/bin/env python3
# totgcta1230: fix every CTA on taxionthego.co.uk and add a WhatsApp button kept out of Google.
#  - 622 broken `href="https://wa.me/"` links (no number) -> point at /taxionthego-booking/ with
#    data-wa="1"; on first REAL user interaction (pointer/scroll/key) a tiny script upgrades them
#    to the WhatsApp link. Googlebot's renderer fires no such events, so no wa.me number ever
#    appears in the crawled DOM, and the static HTML never contains the number at all.
#  - href="/book/" and dead /book.html -> direct to /taxionthego-booking/ (cuts a 301 hop).
#  - every page gets a floating WhatsApp button (hidden until interaction) in a data-nosnippet div.
# Number: 00442088889988 -> wa.me/442088889988 (assembled in JS, split; never in HTML).
import io, os, re, sys, json

APPLY = "--apply" in sys.argv
ROOT = "/var/www/taxionthego.co.uk"
LOG = "/root/px/totgcta1230.jsonl"
MARK = "totgwa1230"
SKIP_DIRS = {"api", "assets", "booking-logs"}

SNIPPET = """<div data-nosnippet id="totgwa1230"><a id="twa-fab" href="/taxionthego-booking/" data-wa="1" rel="nofollow noopener" aria-label="Chat to us" style="position:fixed;right:18px;bottom:18px;z-index:9999;display:none;align-items:center;gap:8px;background:#25D366;color:#fff;font:700 15px/1 system-ui,sans-serif;padding:14px 20px;border-radius:999px;box-shadow:0 8px 22px rgba(0,0,0,.3);text-decoration:none">&#128172; Chat to us</a></div>
<script>(function(){var done=0;function go(){if(done)return;done=1;var n=['44','2088','88','9988'].join('');var h='https://wa.me/'+n+'?text='+encodeURIComponent('Hi Taxi On The Go, I would like a fixed price for a journey.');var l=document.querySelectorAll('[data-wa]');for(var i=0;i<l.length;i++){l[i].setAttribute('href',h);l[i].setAttribute('target','_blank');l[i].setAttribute('rel','nofollow noopener');}var f=document.getElementById('twa-fab');if(f)f.style.display='flex';}['pointerdown','touchstart','scroll','keydown','mousemove'].forEach(function(e){window.addEventListener(e,go,{once:true,passive:true});});})();</script>"""

def main():
    out = {"files": 0, "wa_fixed": 0, "book_fixed": 0, "snippet": 0, "skipped": 0}
    has_bookhtml = os.path.exists(os.path.join(ROOT, "book.html"))
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if not fn.endswith(".html"): continue
            p = os.path.join(dirpath, fn)
            try:
                s = io.open(p, encoding="utf-8", errors="surrogateescape").read()
            except Exception:
                out["skipped"] += 1; continue
            orig = s
            n1 = s.count('href="https://wa.me/"')
            if n1:
                s = s.replace('href="https://wa.me/"', 'href="/taxionthego-booking/" data-wa="1"')
                out["wa_fixed"] += n1
            n2 = s.count('href="/book/"')
            if n2:
                s = s.replace('href="/book/"', 'href="/taxionthego-booking/"')
                out["book_fixed"] += n2
            if not has_bookhtml and 'href="/book.html"' in s:
                s = s.replace('href="/book.html"', 'href="/taxionthego-booking/"')
                out["book_fixed"] += 1
            if MARK not in s and "</body>" in s:
                s = s.replace("</body>", SNIPPET + "\n</body>", 1)
                out["snippet"] += 1
            if s != orig:
                out["files"] += 1
                if APPLY:
                    io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
    # --- hub: state the primary category plainly + collapse to one column on phones ---
    hubp = os.path.join(ROOT, "dartford-taxi.html")
    if os.path.exists(hubp):
        h = io.open(hubp, encoding="utf-8", errors="surrogateescape").read()
        oh = h
        if "totgdartcat" not in h and "totgdart1230" in h:
            h = h.replace(
                "<p style='margin:0 0 12px'>Fixed-price cars to and from Dartford across south-east London, north Kent, the Medway towns and over the Crossing into Essex:</p>",
                "<p id='totgdartcat' style='margin:0 0 6px;font-size:1.02rem'><strong style='color:#ffd84d'>Our primary service:</strong> fixed-price private hire to and from Dartford &mdash; this 20-mile patch across south-east London, north Kent, the Medway towns and over the Crossing into Essex is our core area, covered 24/7.</p>"
                "<p style='margin:0 0 12px'>Pick your route:</p>"
                "<style>@media(max-width:640px){#totgdart1230 ul{columns:1 !important}#totgdart1230{margin:16px 10px !important}}</style>", 1)
        if h != oh:
            out["hub_cat"] = True
            if APPLY: io.open(hubp, "w", encoding="utf-8", errors="surrogateescape").write(h)
    # homepage strip wording -> category-first
    for f in ("index.html", "areas-we-cover.html"):
        p = os.path.join(ROOT, f)
        if not os.path.exists(p): continue
        t = io.open(p, encoding="utf-8", errors="surrogateescape").read()
        ot = t
        t = t.replace("<strong>Dartford &amp; 20 miles around:</strong> fixed-price cars to and from every nearby town &mdash;",
                      "<strong>Our core area &mdash; Dartford &amp; 20 miles around:</strong> fixed-price cars to and from every nearby town, 24/7 &mdash;", 1)
        if t != ot:
            out["strip_cat"] = out.get("strip_cat", 0) + 1
            if APPLY: io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(t)
    # mobile polish for the new Dartford route pages: full-width tap targets
    MCSS = ("<style id='totgdartcss'>@media(max-width:600px){main h1{font-size:1.45rem}"
            "main a[href='/taxionthego-booking/']{display:block;text-align:center}"
            "main nav{font-size:.82rem}main ul{padding-left:18px}}</style>")
    fixed_css = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if not fn.endswith(".html"): continue
            p = os.path.join(dirpath, fn)
            try: s = io.open(p, encoding="utf-8", errors="surrogateescape").read()
            except Exception: continue
            if "totgfare1230" in s and "totgdartcss" not in s:
                s = s.replace("</head>", MCSS + "</head>", 1)
                fixed_css += 1
                if APPLY: io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
    out["mobile_css"] = fixed_css
    out["applied"] = APPLY
    with io.open(LOG, "a", encoding="utf-8") as lg:
        lg.write(json.dumps(out) + "\n")
    print(json.dumps(out))

if __name__ == "__main__":
    main()
