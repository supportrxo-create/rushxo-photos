#!/usr/bin/env python3
# primary1231: primary/secondary architecture pass for rushxo + taxionthego.
# 1) Regenerate /llm/*.md for every sitemap page (new set), delete stale .md,
#    add missing <link rel="alternate" type="text/markdown"> tags.
# 2) Rebuild llms.txt primary-first (DeepSeek-agreed ordering).
# 3) rushxo: create /favicon.svg (3,356 pages reference it), de-orphan 93 pages
#    via a grouped section on more-taxi-routes.html.
# 4) totg: move homepage sections #regional-guides + #family-booking-guides to
#    directory-hubs.html (secondary), leave one link behind on the homepage.
# Usage: python3 primary1231.py [--apply]
import os, re, sys, glob, json, html, datetime

APPLY = "--apply" in sys.argv
TODAY = "2026-12-31"

def rd(p): return open(p, encoding="utf-8", errors="surrogateescape").read()
def wr(p, s):
    if APPLY: open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)

def txt(x): return html.unescape(re.sub(r"<[^>]+>", " ", x)).replace("\u00a0", " ").strip()

def extract(s):
    t = (re.search(r"<title>([^<]*)</title>", s) or [None, ""])[1].strip()
    d = (re.search(r'<meta\s+name="description"\s+content="([^"]*)"', s) or
         re.search(r'<meta\s+content="([^"]*)"\s+name="description"', s) or [None, ""])[1].strip()
    h1m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    h1 = txt(h1m.group(1))[:140] if h1m else t
    fares = []
    for fm in re.finditer(r"[Ff]rom\s*(?:&#163;|£)\s*\d+[^<&]{0,60}", s):
        f = txt(fm.group(0).replace("&#163;", "£"))
        if f not in fares: fares.append(f)
        if len(fares) >= 5: break
    return t, html.unescape(d), h1, fares

LINKRE = re.compile(r'<link[^>]*type="text/markdown"[^>]*>')
HREFMD = re.compile(r'href="[^"]*?/llm/([^"]+\.md)"')

def site_pass(SITE, ROOT, DOM, FACTS, BOOK, PRIMARY_HEAD, SECTIONS):
    print("==", SITE)
    import xml.etree.ElementTree as ET
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [u.text.strip() for u in ET.parse(ROOT + "/sitemap.xml").getroot().findall(".//s:loc", ns)]
    gen = set(); made = kept = linked = skipped = 0
    os.makedirs(ROOT + "/llm", exist_ok=True)
    for u in locs:
        path = u.replace(DOM, "").strip("/")
        if path == "": f = ROOT + "/index.html"; slug = "index"
        elif path.endswith(".html"): f = ROOT + "/" + path; slug = path[:-5].replace("/", "-")
        else:
            f = ROOT + "/" + path + ".html"; slug = path.replace("/", "-")
            if not os.path.isfile(f): f = ROOT + "/" + path + "/index.html"
        if not os.path.isfile(f): skipped += 1; continue
        s = rd(f)
        lm = LINKRE.search(s)
        mdname = None
        if lm:
            hm = HREFMD.search(lm.group(0))
            if hm: mdname = hm.group(1)
        if not mdname: mdname = slug + ".md"
        t, d, h1, fares = extract(s)
        if not t: skipped += 1; continue
        md = ["---", f'title: "{t.replace(chr(34), chr(39))}"',
              f'description: "{d.replace(chr(34), chr(39))[:300]}"',
              f'canonical_url: "{u}"', f'site: "{FACTS[0]}"', 'language: "en-GB"',
              f'generated: "{TODAY}"', "---", "", "# " + h1, "", "> " + (d or t), "",
              "## Key facts", ""]
        md += ["- " + k for k in FACTS[1]]
        if fares:
            md += ["", "## Fares shown on this page", ""] + ["- " + f for f in fares]
        md += ["", "## Book", "", f"Book online: {BOOK}", ""]
        wr(ROOT + "/llm/" + mdname, "\n".join(md))
        gen.add(mdname); made += 1
        if not lm and "</head>" in s:
            tag = f'<link href="{DOM}/llm/{mdname}" rel="alternate" title="LLM-friendly version" type="text/markdown"/>'
            s2 = s.replace("</head>", tag + "</head>", 1)
            wr(f, s2); linked += 1
    old = [x for x in os.listdir(ROOT + "/llm") if x.endswith(".md") and x not in gen]
    if APPLY:
        for x in old: os.remove(ROOT + "/llm/" + x)
    # llms.txt
    lp = ROOT + "/llms.txt"
    head = []
    if os.path.isfile(lp):
        for ln in rd(lp).splitlines():
            if ln.startswith("## "): break
            head.append(ln)
    out = head + ["", "## Main pages", ""]
    for label, url in PRIMARY_HEAD:
        out.append(f"- [{label}]({DOM}{url})")
    for sec, items in SECTIONS:
        out += ["", "## " + sec, ""] + [f"- [{l}]({DOM}{u})" for l, u in items]
    out += ["", "## Everything else", "",
            f"- [Full sitemap]({DOM}/sitemap.xml)",
            f"- Per-page LLM versions live under {DOM}/llm/ (linked from each page's head).", ""]
    wr(lp, "\n".join(out))
    print(SITE, "md made:", made, "stale removed:", len(old), "link tags added:", linked,
          "skipped:", skipped, "llms.txt rebuilt:", len(out), "lines")

# ---- run totg
site_pass("totg", "/var/www/taxionthego.co.uk", "https://taxionthego.co.uk",
    ("Taxi On The Go", ["Pre-booked private hire based in Dartford, covering SE London and Kent.",
      "Fixed price agreed before you travel - no meter, no surge.",
      "Airport, cruise and long-distance transfers, 24/7.", "Card payment accepted."]),
    "https://taxionthego.co.uk/taxionthego-booking/",
    [("Dartford taxi (primary service)", "/dartford-taxi.html"),
     ("Areas we cover", "/areas-we-cover.html"),
     ("Dartford to Gatwick", "/dartford-to-gatwick-taxi.html"),
     ("Dartford to Heathrow", "/dartford-to-heathrow-taxi.html"),
     ("Bluewater to Dartford", "/bluewater-to-dartford-taxi.html"),
     ("Book online", "/taxionthego-booking/")],
    [("Hubs (secondary)", [("Routes directory", "/directory-routes.html"),
       ("Airports directory", "/directory-airports.html"),
       ("All hubs", "/directory-hubs.html"), ("City hubs", "/hubs/cities/"),
       ("London event venues", "/hubs/events-london/")])])

# ---- run rxo
site_pass("rxo", "/var/www/rushxo.co.uk", "https://rushxo.co.uk",
    ("Rushxo", ["Pre-booked private hire: London airport taxis and chauffeurs, UK-wide.",
      "Fixed fare confirmed at booking - no surge, no meter.",
      "Saloon, executive, MPV and V-Class vehicles for groups and luggage.",
      "24/7 service, card payment accepted."]),
    "https://rushxo.co.uk/rushxo-booking.html",
    [("Airport taxi routes (primary)", "/routes.html"),
     ("All routes", "/all-routes.html"),
     ("London taxi routes", "/london-taxi-routes.html"),
     ("Coverage area", "/rushxo-coverage-area.html"),
     ("Book online", "/rushxo-booking.html")],
    [("Secondary hubs", [("Local taxi areas", "/local-taxi-areas.html"),
       ("More taxi routes", "/more-taxi-routes.html"), ("Blog", "/blog-hub.html"),
       ("English hub", "/rushxo-english-hub.html")])])

# ---- rxo favicon.svg
FAV = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
       '<rect width="64" height="64" rx="12" fill="#0f1923"/>'
       '<text x="32" y="44" font-family="Arial,Helvetica,sans-serif" font-size="36" '
       'font-weight="bold" fill="#e8b740" text-anchor="middle">R</text></svg>')
if APPLY: open("/var/www/rushxo.co.uk/favicon.svg", "w").write(FAV)
print("favicon.svg written")

# ---- rxo orphans -> more-taxi-routes.html
orph = json.load(open("/root/px/hubs1231-rxo.json"))["orphans"]
hub = "/var/www/rushxo.co.uk/more-taxi-routes.html"
s = rd(hub)
if "rxorph1231" not in s:
    items = []
    for r in sorted(orph):
        p = "/var/www/rushxo.co.uk/" + r
        if not os.path.isfile(p): continue
        t = (re.search(r"<title>([^<]*)</title>", rd(p)) or [None, r])[1].split("|")[0].strip()
        items.append(f'<li><a href="/{r}">{html.escape(t[:70])}</a></li>')
    sec = ('<section id="rxorph1231" style="max-width:1100px;margin:40px auto;padding:0 20px">'
           "<h2>More Rushxo pages</h2><ul style=\"columns:2;line-height:1.9\">"
           + "".join(items) + "</ul></section>")
    i = s.rfind("</main>")
    if i == -1: i = s.rfind("</body>")
    wr(hub, s[:i] + sec + s[i:])
    print("orphans linked:", len(items))
else:
    print("orphan section already present")

# ---- totg homepage: move guide sections to directory-hubs.html
hp = "/var/www/taxionthego.co.uk/index.html"
dh = "/var/www/taxionthego.co.uk/directory-hubs.html"
s = rd(hp)
moved = []
for sid in ("regional-guides", "family-booking-guides"):
    m = re.search(r'<section id="' + sid + r'".*?</section>', s, re.S)
    if m: moved.append(m.group(0)); s = s.replace(m.group(0), "", 1)
if moved and "totgsec1231" not in s:
    s = s.replace("</main>", '<section id="totgsec1231" style="text-align:center;padding:28px 16px">'
                  '<a href="/directory-hubs.html" style="font-weight:700">Browse all guides &amp; directories &rarr;</a></section></main>', 1) \
        if "</main>" in s else s
    wr(hp, s)
    d = rd(dh)
    i = d.rfind("</main>")
    if i == -1: i = d.rfind("</body>")
    wr(dh, d[:i] + '<div id="totgsec1231moved">' + "".join(moved) + "</div>" + d[i:])
    print("totg homepage sections moved:", len(moved))
else:
    print("totg homepage: nothing to move (moved:", len(moved), ")")
print("DONE", "APPLY" if APPLY else "DRY")
