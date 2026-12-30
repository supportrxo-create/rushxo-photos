#!/usr/bin/env python3
# totgdart1230: cover every notable place within ~20 miles of Dartford on taxionthego.co.uk,
# both directions (dartford-to-X and X-to-dartford), discoverable by INTERNAL LINKS ALONE:
#  - every new page links: reverse page, the dartford-taxi.html hub, 6 nearest neighbours,
#    and the existing Dartford airport routes (no page is ever an orphan, <=3 clicks from home)
#  - dartford-taxi.html gets the full A-Z of the new routes; index.html and areas-we-cover.html
#    get a short strip to the hub section (Googlebot refresh-crawls those daily)
# No sitemap changes (per instruction). No invented fares: the fare panel is CTA-led with a
# <!--totgfare1230--> marker for a later engine-fare pass once /api/quote.php is fixed.
import io, math, os, re, json, sys

APPLY = "--apply" in sys.argv
ROOT = "/var/www/taxionthego.co.uk"
DONOR = os.path.join(ROOT, "dartford-to-gatwick-taxi.html")
LOG = "/root/px/totgdart1230.jsonl"
BASE = "https://taxionthego.co.uk"
DART = (51.446, 0.218)

# slug: (Name, lat, lng, tag)
P = {
 "bexleyheath": ("Bexleyheath", 51.459, 0.138, "selondon"),
 "bexley": ("Bexley", 51.441, 0.150, "selondon"),
 "sidcup": ("Sidcup", 51.426, 0.104, "selondon"),
 "welling": ("Welling", 51.462, 0.110, "selondon"),
 "eltham": ("Eltham", 51.451, 0.052, "selondon"),
 "woolwich": ("Woolwich", 51.491, 0.069, "selondon"),
 "greenwich": ("Greenwich", 51.483, -0.009, "selondon"),
 "blackheath": ("Blackheath", 51.465, 0.009, "selondon"),
 "lewisham": ("Lewisham", 51.464, -0.013, "selondon"),
 "plumstead": ("Plumstead", 51.487, 0.084, "selondon"),
 "thamesmead": ("Thamesmead", 51.500, 0.100, "selondon"),
 "abbey-wood": ("Abbey Wood", 51.487, 0.121, "selondon"),
 "erith": ("Erith", 51.480, 0.175, "selondon"),
 "belvedere": ("Belvedere", 51.492, 0.157, "selondon"),
 "crayford": ("Crayford", 51.452, 0.180, "selondon"),
 "chislehurst": ("Chislehurst", 51.412, 0.075, "selondon"),
 "orpington": ("Orpington", 51.374, 0.098, "selondon"),
 "bromley": ("Bromley", 51.406, 0.015, "selondon"),
 "greenhithe": ("Greenhithe", 51.450, 0.285, "kent"),
 "bluewater": ("Bluewater Shopping Centre", 51.439, 0.270, "kent"),
 "swanscombe": ("Swanscombe", 51.448, 0.308, "kent"),
 "ebbsfleet": ("Ebbsfleet", 51.443, 0.321, "kent"),
 "northfleet": ("Northfleet", 51.440, 0.340, "kent"),
 "gravesend": ("Gravesend", 51.442, 0.368, "kent"),
 "meopham": ("Meopham", 51.364, 0.355, "kent"),
 "longfield": ("Longfield", 51.395, 0.300, "kent"),
 "new-ash-green": ("New Ash Green", 51.365, 0.300, "kent"),
 "south-darenth": ("South Darenth", 51.405, 0.255, "kent"),
 "sutton-at-hone": ("Sutton-at-Hone", 51.413, 0.235, "kent"),
 "farningham": ("Farningham", 51.380, 0.215, "kent"),
 "eynsford": ("Eynsford", 51.367, 0.213, "kent"),
 "wilmington": ("Wilmington", 51.432, 0.200, "kent"),
 "swanley": ("Swanley", 51.397, 0.172, "swanley"),
 "hextable": ("Hextable", 51.417, 0.180, "swanley"),
 "sevenoaks": ("Sevenoaks", 51.272, 0.190, "swanley"),
 "otford": ("Otford", 51.312, 0.192, "swanley"),
 "kemsing": ("Kemsing", 51.303, 0.230, "swanley"),
 "west-kingsdown": ("West Kingsdown", 51.340, 0.270, "swanley"),
 "wrotham": ("Wrotham", 51.310, 0.310, "swanley"),
 "borough-green": ("Borough Green", 51.290, 0.300, "swanley"),
 "rochester": ("Rochester", 51.388, 0.505, "medway"),
 "strood": ("Strood", 51.393, 0.478, "medway"),
 "chatham": ("Chatham", 51.380, 0.540, "medway"),
 "gillingham": ("Gillingham", 51.389, 0.548, "medway"),
 "rainham-kent": ("Rainham (Kent)", 51.360, 0.610, "medway"),
 "grays": ("Grays", 51.475, 0.330, "essex"),
 "tilbury": ("Tilbury", 51.463, 0.358, "essex"),
 "west-thurrock": ("West Thurrock", 51.477, 0.283, "essex"),
 "chafford-hundred": ("Chafford Hundred", 51.485, 0.300, "essex"),
 "purfleet": ("Purfleet", 51.481, 0.254, "essex"),
 "aveley": ("Aveley", 51.502, 0.252, "essex"),
 "south-ockendon": ("South Ockendon", 51.520, 0.273, "essex"),
 "stanford-le-hope": ("Stanford-le-Hope", 51.513, 0.424, "essex"),
 "basildon": ("Basildon", 51.572, 0.460, "essex"),
 "brentwood": ("Brentwood", 51.621, 0.305, "essex"),
 "upminster": ("Upminster", 51.558, 0.251, "essex"),
 "hornchurch": ("Hornchurch", 51.556, 0.219, "essex"),
 "romford": ("Romford", 51.575, 0.183, "essex"),
 "dagenham": ("Dagenham", 51.554, 0.134, "essex"),
 "barking": ("Barking", 51.536, 0.081, "essex"),
}

ROUTEBITS = {
 "selondon": "along the A2 and A207 corridor",
 "kent": "through the lanes and A-roads of north-west Kent",
 "swanley": "via the A20 and M25 junction 3 corridor",
 "medway": "straight down the A2/M2 towards the Medway towns",
 "essex": "over the QE2 Bridge at the Dartford Crossing",
}
WHO = {
 "selondon": "Commuters, hospital visits to Darent Valley, families heading between the boroughs and Kent, and nights out that end long after the trains thin out.",
 "kent": "Bluewater shifts and shopping runs, school and college terms, village pickups the buses barely serve, and connections onto the A2 for London or the coast.",
 "swanley": "M25-corridor commutes, Brands Hatch event days, village runs around the Darent Valley and school pickups that need a car on time rather than nearly on time.",
 "medway": "Universities at Medway, dockyard and retail shifts, and families splitting weekends between the Medway towns and the Dartford side of the A2.",
 "essex": "Cross-river trips the trains cannot make directly: Lakeside and work shifts, family visits either side of the Thames, and connections to c2c and Elizabeth line stations.",
}

def mi(a, b):
    la = math.radians(b[0] - a[0]) * 69.0
    lo = math.radians(b[1] - a[1]) * 69.0 * math.cos(math.radians((a[0] + b[0]) / 2)) / math.radians(1)
    return math.hypot((b[0] - a[0]) * 69.0, (b[1] - a[1]) * 69.0 * math.cos(math.radians((a[0] + b[0]) / 2)))

def neighbours(slug, n=6):
    la, lo = P[slug][1], P[slug][2]
    ds = sorted(((mi((la, lo), (v[1], v[2])), s) for s, v in P.items() if s != slug))
    return [s for _, s in ds[:n]]

def faq_ld(qs):
    return json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]}, ensure_ascii=False)

def crumbs_ld(title, slug):
    return json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Dartford taxi", "item": BASE + "/dartford-taxi.html"},
        {"@type": "ListItem", "position": 3, "name": title, "item": BASE + "/" + slug}]}, ensure_ascii=False)

def build_main(a_name, b_name, a_is_dart, slug, tag, dist, rel_links):
    frm, to = a_name, b_name
    title = "%s to %s Taxi" % (frm, to)
    rb = ROUTEBITS[tag]
    if a_is_dart:
        intro = ("A pre-booked %s taxi means the car is outside at the time you chose, the route %s is planned before you get in, "
                 "and the price for the whole car is fixed before you travel." % (title.lower().replace(" taxi", ""), rb))
    else:
        intro = ("Starting in %s? Your driver plans the run %s into Dartford before pickup, and the fare for the whole car is "
                 "fixed when you book &mdash; no meter ticking over at the Crossing or in town traffic." % (frm, rb))
    faqs = [
     ("Is the %s to %s fare fixed?" % (frm, to),
      "Yes. You see one fixed price for the whole car in the booking form before you pay, and it does not change on the day."),
     ("How long does %s to %s take?" % (frm, to),
      "It is roughly %d miles in a straight line; the booking form shows the road route and timing for your exact pickup, date and hour." % round(dist)),
     ("Can a group with luggage book this route?",
      "Yes. Set passengers and bags in the form and every vehicle that fits is priced, from saloons to MPVs and 8-seaters at one per-car fare."),
    ]
    vis_faq = "".join("<section><h3>%s</h3><p>%s</p></section>" % (q, a) for q, a in faqs)
    rel = "".join('<li><a href="/%s">%s</a></li>' % (u, t) for u, t in rel_links)
    return ("""<main><div style="max-width:1000px;margin:0 auto;padding:32px 20px 46px">
<nav style="font-size:.9rem;margin:0 0 14px"><a href="/">Home</a> &#8250; <a href="/dartford-taxi.html">Dartford taxi</a> &#8250; %s</nav>
<h1>%s</h1>
<p>%s</p>
<section><h2>Your fare for this route</h2><!--totgfare1230:%s-->
<p>One fixed price for the whole car, shown in the booking form before you pay &mdash; it takes under a minute with your postcode, date and time. No surge, no meter, no card surprises.</p>
<p><a href="/book/" style="display:inline-block;background:#ffd84d;color:#1a1a1a;padding:12px 26px;border-radius:999px;font-weight:800;text-decoration:none">Get my fixed price</a></p></section>
<section><h2>The route</h2>
<p>The run goes %s &mdash; about %d miles as the crow flies, with the road route and live timing shown when you book. Your driver follows traffic on the day, and the fixed fare means hold-ups cost you nothing extra.</p></section>
<section><h2>Who books this trip</h2><p>%s</p></section>
<section><h2>Your questions answered</h2>%s</section>
<section><h2>Nearby routes</h2><ul>%s</ul></section>
</div></main>""") % (title, title + " &mdash; Fixed Price, 24/7", intro, slug, rb, round(dist), WHO[tag], vis_faq, rel)

def make_page(donor_head, donor_tail, slug_out, frm_name, to_name, a_is_dart, pslug, tag, dist, rel_links):
    title_txt = "%s to %s Taxi | Fixed Price, 24/7 | Taxi On The Go" % (frm_name, to_name)
    desc = ("Pre-booked %s to %s taxi with one fixed price for the whole car, shown before you pay. "
            "Saloons to 8-seaters, 24/7. Book online in a minute." % (frm_name, to_name))
    h = donor_head
    h = re.sub(r"<title>.*?</title>", "<title>%s</title>" % title_txt.replace("&", "&amp;"), h, count=1, flags=re.S)
    h = re.sub(r'(<meta content=")[^"]*(" name="description")', lambda m: m.group(1) + desc + m.group(2), h, count=1)
    h = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), h, count=1)
    h = h.replace("dartford-to-gatwick-taxi.html", slug_out)
    for pr in ("og:title", "twitter:title"):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + title_txt + m.group(2), h)
    for pr in ("og:description", "twitter:description"):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + desc + m.group(2), h)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', "", h, flags=re.S)
    ld = ('<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script>'
          % (crumbs_ld("%s to %s Taxi" % (frm_name, to_name), slug_out),
             faq_ld([("Is the %s to %s fare fixed?" % (frm_name, to_name),
                      "Yes. You see one fixed price for the whole car in the booking form before you pay, and it does not change on the day."),
                     ("Can a group with luggage book this route?",
                      "Yes. Set passengers and bags in the form and every vehicle that fits is priced, from saloons to MPVs and 8-seaters at one per-car fare.")])))
    h = h.replace("</head>", ld + "</head>", 1)
    body = build_main(frm_name, to_name, a_is_dart, pslug, tag, dist, rel_links)
    return h + body + donor_tail

def main():
    s = io.open(DONOR, encoding="utf-8", errors="surrogateescape").read()
    mi_ = s.find("<main")
    donor_head = s[:mi_]
    donor_tail = "\n" + s[s.find("<footer"):]
    out = []
    made = []
    for slug, (name, la, lo, tag) in P.items():
        dist = mi(DART, (la, lo))
        if dist > 20.5:
            out.append({"p": slug, "skip": "beyond-20mi", "mi": round(dist, 1)}); continue
        nb = neighbours(slug)
        for a_is_dart in (True, False):
            fn = ("dartford-to-%s-taxi.html" % slug) if a_is_dart else ("%s-to-dartford-taxi.html" % slug)
            path = os.path.join(ROOT, fn)
            if os.path.exists(path):
                prev = io.open(path, encoding="utf-8", errors="surrogateescape").read()
                if "Dartford to Dartford" not in prev:
                    out.append({"p": fn, "skip": "exists"}); continue
            rev = ("%s-to-dartford-taxi.html" % slug) if a_is_dart else ("dartford-to-%s-taxi.html" % slug)
            rel = [(rev, ("%s to Dartford taxi" % name) if a_is_dart else ("Dartford to %s taxi" % name)),
                   ("dartford-taxi.html", "Dartford taxi &mdash; all routes")]
            for nslug in nb:
                nname = P[nslug][0]
                nf = ("dartford-to-%s-taxi.html" % nslug) if a_is_dart else ("%s-to-dartford-taxi.html" % nslug)
                rel.append((nf, ("Dartford to %s taxi" % nname) if a_is_dart else ("%s to Dartford taxi" % nname)))
            rel += [("dartford-to-gatwick-taxi.html", "Dartford to Gatwick taxi"),
                    ("dartford-to-heathrow-taxi.html", "Dartford to Heathrow taxi")]
            frm, to = ("Dartford", name) if a_is_dart else (name, "Dartford")
            page = make_page(donor_head, donor_tail, fn, frm, to, a_is_dart, slug, tag, dist, rel)
            if APPLY:
                io.open(path, "w", encoding="utf-8", errors="surrogateescape").write(page)
            made.append((fn, name, a_is_dart))
            out.append({"p": fn, "bytes": len(page), "applied": APPLY})
    # hub A-Z on dartford-taxi.html
    hubp = os.path.join(ROOT, "dartford-taxi.html")
    hs = io.open(hubp, encoding="utf-8", errors="surrogateescape").read()
    if "totgdart1230" not in hs:
        links = []
        for slug in sorted(P, key=lambda x: P[x][0]):
            name = P[slug][0]
            if mi(DART, (P[slug][1], P[slug][2])) > 20.5: continue
            links.append('<li><a href="/dartford-to-%s-taxi.html">Dartford to %s</a> &middot; <a href="/%s-to-dartford-taxi.html">return</a></li>' % (slug, name, slug))
        sec = ("<section id='totgdart1230' style='max-width:1000px;margin:30px auto;padding:24px 20px;background:#1a1a1a;color:#f5f5f5;border-radius:16px'>"
               "<h2 style='color:#ffd84d;margin:0 0 8px'>Every place within 20 miles of Dartford</h2>"
               "<p style='margin:0 0 12px'>Fixed-price cars to and from Dartford across south-east London, north Kent, the Medway towns and over the Crossing into Essex:</p>"
               "<ul style='columns:2;column-gap:28px;list-style:none;padding:0;margin:0;line-height:2'>%s</ul></section>") % "".join(links)
        if "</main>" in hs:
            hs = hs.replace("</main>", sec + "</main>", 1)
        else:
            hs = hs.replace("<footer", sec + "<footer", 1)
        if APPLY: io.open(hubp, "w", encoding="utf-8", errors="surrogateescape").write(hs)
        out.append({"p": "dartford-taxi.html", "hub_links": len(links), "applied": APPLY})
    # strips on index + areas-we-cover
    strip = ("<p id='totgdartlink1230' style='max-width:1000px;margin:18px auto;padding:12px 18px;background:#fff7d6;border-radius:10px'>"
             "<strong>Dartford &amp; 20 miles around:</strong> fixed-price cars to and from every nearby town &mdash; "
             "<a href='/dartford-taxi.html#totgdart1230'>see all Dartford-area routes</a>.</p>")
    for f in ("index.html", "areas-we-cover.html"):
        p = os.path.join(ROOT, f)
        if not os.path.exists(p): continue
        t = io.open(p, encoding="utf-8", errors="surrogateescape").read()
        if "totgdartlink1230" in t: continue
        if "</main>" in t: t = t.replace("</main>", strip + "</main>", 1)
        else: t = t.replace("<footer", strip + "<footer", 1)
        if APPLY: io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(t)
        out.append({"p": f, "strip": True, "applied": APPLY})
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")
    print(json.dumps(out[-6:], indent=0))
    print("PAGES", len(made), "APPLY", APPLY)

if __name__ == "__main__":
    main()
