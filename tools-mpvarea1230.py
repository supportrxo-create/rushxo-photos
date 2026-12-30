#!/usr/bin/env python3
# mpvarea1230: county-area MPV/8-seater pages, one per site, engine fares only, max 8 passengers.
# This run builds ONLY the LTT page (Herts, Beds, Bucks) for approval; the rest follow approval.
# Backups of every edited existing file go to /root/px/mpvarea1230bak/.
import io, os, re, json, shutil, sys

APPLY = "--apply" in sys.argv
L = "/docker/lutontaxitransfers/html"
BAK = "/root/px/mpvarea1230bak"
SLUG = "mpv-8-seater-taxi-herts-beds-bucks.html"
BASE = "https://lutontaxitransfers.co.uk"
DONOR = os.path.join(L, "services", "group-minibus-and-private-hire", "index.html")

# engine-fetched fares (ltt-booking, 2027-01-13 10:00, 6 adults 4 bags)
FARES = [
 ("St Albans", "Victoria, central London", 136, 165, "/luton-airport-to-st-albans-taxi/"),
 ("Watford", "Heathrow Airport", 117, 144, "/luton-airport-to-watford-taxi/"),
 ("Aylesbury", "Luton Airport", 113, 148, None),
 ("Luton Airport", "Victoria, central London", 145, 179, "/booking.html"),
]

def rd(p): return io.open(p, encoding="utf-8", errors="surrogateescape").read()

def bak(p):
    os.makedirs(BAK, exist_ok=True)
    shutil.copy2(p, os.path.join(BAK, p.replace("/", "_")))

def main():
    s = rd(DONOR)
    head = s[:s.find("<main")]
    tail = "\n" + s[s.find("<footer"):]
    T = "MPV &amp; 8-Seater Taxi in Hertfordshire, Bedfordshire &amp; Buckinghamshire | Luton Taxi Transfers"
    Tp = "MPV & 8-Seater Taxi in Hertfordshire, Bedfordshire & Buckinghamshire | Luton Taxi Transfers"
    D = ("MPV and 8-seater taxis across Herts, Beds and Bucks: groups to London and the airports in one vehicle, "
         "one fixed fare. St Albans, Watford, Aylesbury and more, 24/7.")
    head = re.sub(r"<title>.*?</title>", "<title>%s</title>" % T, head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + D + m.group(2), head, count=1)
    head = re.sub(r'(<meta content=")[^"]*(" name="description")', lambda m: m.group(1) + D + m.group(2), head, count=1)
    head = head.replace("/services/group-minibus-and-private-hire/", "/" + SLUG)
    for pr in ("og:title", "twitter:title"):
        head = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + Tp + m.group(2), head)
    for pr in ("og:description", "twitter:description"):
        head = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + D + m.group(2), head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', "", head, flags=re.S)
    faqs = [
     ("How many passengers fit in one vehicle?",
      "Our MPVs take six passengers with luggage and the 8-9 seater takes up to eight passengers with a bag each. Tell us the headcount and bags and we size the vehicle to the party."),
     ("Is the fare per person or per vehicle?",
      "Per vehicle. One fixed price for the whole car, agreed when you book - eight sharing usually pay far less each than separate cars or peak rail tickets."),
     ("Which towns do you cover?",
      "All of Hertfordshire, Bedfordshire and Buckinghamshire - St Albans, Watford, Hemel Hempstead, Stevenage, Luton, Dunstable, Bedford, Milton Keynes, Aylesbury and the villages between, to London, the airports or anywhere in the UK."),
     ("Do you meet groups at the airport?",
      "Yes. On airport pickups the driver tracks the flight and meets you in arrivals with a name board, and the fare does not change if the flight runs late."),
    ]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "MPV & 8-Seater - Herts, Beds & Bucks", "item": BASE + "/" + SLUG}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]}, ensure_ascii=False)
    head = head.replace("</head>", '<script type="application/ld+json">%s</script></head>' % ld, 1)
    rows = ""
    for frm, to, mpv, nine, href in FARES:
        cell = ('<a href="%s">%s</a>' % (href, frm)) if href else frm
        rows += ("<tr><td>%s &#8594; %s</td><td><b>from &#163;%d</b></td><td>from &#163;%d</td></tr>" % (cell, to, mpv, nine))
    vis_faq = "".join("<section><h3>%s</h3><p>%s</p></section>" % (q, a.replace(" - ", " &mdash; ")) for q, a in faqs)
    main_html = ("""<main><div style="max-width:980px;margin:0 auto;padding:30px 18px 46px">
<nav style="font-size:.9rem;margin:0 0 14px"><a href="/">Home</a> &#8250; MPV &amp; 8-Seater &mdash; Herts, Beds &amp; Bucks</nav>
<h1>MPV &amp; 8-Seater Taxi across Hertfordshire, Bedfordshire &amp; Buckinghamshire</h1>
<p>Six, seven or eight of you heading to London, the airports or across the country? One MPV or 8-seater takes the whole party and the luggage together, at one fixed fare for the vehicle &mdash; agreed when you book, whatever the M1 or M25 does on the day.</p>
<section><h2>Example group fares from our booking engine</h2>
<p>Live from-fares for a weekday pickup &mdash; each is the price for the whole vehicle, not per person:</p>
<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;min-width:430px">
<thead><tr style="background:#1d2d50;color:#fff"><th style="padding:10px;text-align:left">Journey</th><th style="padding:10px">MPV (6)</th><th style="padding:10px">8-seater</th></tr></thead>
<tbody>""" + rows + """</tbody></table></div>
<style>main td{padding:9px 10px;border-bottom:1px solid #dfe3ee;text-align:center}main td:first-child{text-align:left}
@media(max-width:600px){main h1{font-size:1.4rem}main a.btn1230{display:block;text-align:center}}</style>
<p style="margin:14px 0 0"><a class="btn1230" href="/booking.html" style="display:inline-block;background:#1d2d50;color:#fff;padding:13px 26px;border-radius:999px;font-weight:700;text-decoration:none">Price my group trip</a></p></section>
<section><h2>Who travels in the big cars</h2>
<p>Families flying from Luton with buggies and car seats (child seats on request). Friends sharing an airport run to Heathrow or Gatwick instead of three separate cars. Student house moves between the university towns. Work teams heading to London for the day &mdash; one vehicle, one receipt, everyone together.</p></section>
<section><h2>Across all three counties, 24/7</h2>
<p>From <a href="/luton-airport-to-st-albans-taxi/">St Albans</a>, <a href="/luton-airport-to-watford-taxi/">Watford</a>, Hemel Hempstead and Stevenage in Hertfordshire; Luton, Dunstable and Bedford in Bedfordshire; Milton Keynes, Aylesbury and High Wycombe in Buckinghamshire &mdash; to London, every airport, and long-distance runs across the UK. See the <a href="/fleet/mpv/">MPV</a> and <a href="/fleet/9-seater/">8&#8211;9 seater</a> in the fleet.</p></section>
<section><h2>Your questions answered</h2>""" + vis_faq + """</section>
</div></main>""")
    page = head + main_html + tail
    outp = os.path.join(L, SLUG)
    res = {"page": SLUG, "bytes": len(page), "applied": APPLY}
    if APPLY:
        io.open(outp, "w", encoding="utf-8", errors="surrogateescape").write(page)
        # hub link from the group-minibus service page + fleet/mpv
        for hub, anchor in [(DONOR, "</main>"), (os.path.join(L, "fleet", "mpv", "index.html"), "</main>")]:
            if not os.path.exists(hub): continue
            h = rd(hub)
            if SLUG in h: continue
            bak(hub)
            link = ('<p style="max-width:980px;margin:18px auto;padding:12px 16px;background:#eef2fb;border-radius:10px">'
                    'Covering <a href="/%s">Hertfordshire, Bedfordshire &amp; Buckinghamshire &mdash; MPV &amp; 8-seater fares</a>.</p>' % SLUG)
            h = h.replace(anchor, link + anchor, 1) if anchor in h else h.replace("<footer", link + "<footer", 1)
            io.open(hub, "w", encoding="utf-8", errors="surrogateescape").write(h)
        sm = os.path.join(L, "sitemap.xml")
        t = rd(sm)
        if SLUG not in t:
            bak(sm)
            t = t.replace("</urlset>", "<url><loc>%s/%s</loc></url>\n</urlset>" % (BASE, SLUG))
            io.open(sm, "w", encoding="utf-8").write(t)
    print(json.dumps(res))

if __name__ == "__main__":
    main()
