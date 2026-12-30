#!/usr/bin/env python3
# mpv1230: MPV/group targeting across the estate, aimed at journeys INTO London
# (airports, stations, ports, events, boroughs, counties), per the Ads keyword report
# (mpv taxi to heathrow / 8 seater airport taxi / minibus airport transfer / group airport transfer).
# All fares are engine-fetched (hltfares1230.json, lmfares1230.json) or omitted. Unique design per site.
# Jobs: 7 inserts (LT247, LTT, GLT, GAT, ATH, TOTG, rushxo) + HLT dedicated page + WFC NYE page.
import io, os, re, json, sys, math

APPLY = "--apply" in sys.argv
LOG = "/root/px/mpv1230.jsonl"
OUT = []

def rd(p): return io.open(p, encoding="utf-8", errors="surrogateescape").read()
def wv(p, s):
    if APPLY: io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)

def insert(path, marker, block, anchor_list):
    if not os.path.exists(path): return {"f": path, "skip": "missing"}
    s = rd(path)
    if marker in s: return {"f": path, "skip": "already"}
    for a in anchor_list:
        i = s.find(a)
        if i >= 0:
            s = s[:i] + block + s[i:]
            wv(path, s)
            return {"f": path, "anchor": a, "applied": APPLY}
    return {"f": path, "skip": "no-anchor"}

HLTF = json.load(open("/root/px/hltfares1230.json"))
LMF = json.load(open("/root/px/lmfares1230.json"))

def hlt_v(slug):
    vs = (HLTF.get(slug, {}).get("raw_sample") or {}).get("vehicles") or []
    return {x["key"]: x["fare"] for x in vs}

# ---------------- 1. LT247: fare table on the prices page ----------------
def lt247():
    d = LMF["l247-booking"]
    rows = [("Victoria (central London)", "victoria"), ("King&#8217;s Cross St Pancras", "kings-cross"),
            ("Canary Wharf", "canary-wharf"), ("Wembley Stadium", "wembley"), ("The O2", "the-o2")]
    tr = "".join("<tr><td>%s</td><td>&#163;%d</td><td>&#163;%d</td><td>&#163;%d</td></tr>"
                 % (lbl, d[k]["saloon"], d[k]["mpv"], d[k]["nine"]) for lbl, k in rows if d.get(k, {}).get("mpv"))
    pp = int(math.ceil(d["victoria"]["nine"] / 8.0))
    block = ("""<section id="l247mpv1230" style="margin:34px 0;padding:26px 22px;border:2px solid #176b3a;border-radius:16px;background:#f3faf5">
<h2 style="margin:0 0 6px;color:#0e4a26">Travelling as a group? MPV &amp; 8-seater fares from Luton Airport</h2>
<p style="margin:0 0 14px">One vehicle, one fixed fare for the whole party &mdash; booked before you fly, with the driver meeting you in arrivals. Live fares from our booking engine:</p>
<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;min-width:480px">
<thead><tr style="background:#176b3a;color:#fff"><th style="padding:10px;text-align:left">Luton Airport to</th><th style="padding:10px">Saloon (4)</th><th style="padding:10px">MPV (6)</th><th style="padding:10px">8-seater</th></tr></thead>
<tbody>""" + tr + """</tbody></table></div>
<p style="margin:12px 0 0;font-size:.95rem">Eight sharing the 8-seater to Victoria works out at about &#163;""" + str(pp) + """ each &mdash; door to door with the luggage in the back, no transfers at St Pancras.</p>
<p style="margin:14px 0 0"><a href="/booking.html" style="display:inline-block;background:#176b3a;color:#fff;padding:12px 24px;border-radius:999px;font-weight:700;text-decoration:none">Get your group fare</a>
<a href="tel:+441234639882" style="display:inline-block;margin-left:10px;padding:12px 24px;border:2px solid #176b3a;border-radius:999px;font-weight:700;text-decoration:none;color:#0e4a26">Call 01234 639882</a></p>
<style>#l247mpv1230 td{padding:9px 10px;border-bottom:1px solid #cfe5d6;text-align:center}#l247mpv1230 td:first-child{text-align:left}</style>
</section>""")
    return insert("/docker/lutontaxi247/html/luton-airport-taxi-prices/index.html", "l247mpv1230", block, ["</main>"])

# ---------------- 2. LTT: arrival timeline strip on the homepage ----------------
def ltt():
    d = LMF["ltt-booking"]
    chips = "".join('<span style="display:inline-block;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.3);border-radius:999px;padding:8px 16px;margin:4px 6px 0 0">%s &mdash; MPV from &#163;%d</span>'
        % (lbl, d[k]["mpv"]) for lbl, k in [("King&#8217;s Cross", "kings-cross"), ("Victoria", "victoria"), ("Wembley", "wembley"), ("The O2", "the-o2")] if d.get(k, {}).get("mpv"))
    steps = "".join('<div style="flex:1;min-width:150px;padding:14px;border-left:3px solid #b79aff"><strong style="color:#d9c8ff">%s</strong><p style="margin:6px 0 0;font-size:.92rem;color:#cfc6e8">%s</p></div>' % x for x in [
        ("1. You land", "Your driver tracks the flight and adjusts to the real landing time."),
        ("2. Name board", "Meet in Luton arrivals &mdash; no app pins, no car-park trek with the cases."),
        ("3. Everyone in", "Six to eight seats, luggage space to match &mdash; the whole party in one vehicle."),
        ("4. M1 into London", "One fixed fare to the door, agreed when you booked.")])
    block = ("""<section id="lttmpv1230" style="margin:36px auto;max-width:1100px;padding:30px 24px;border-radius:18px;background:linear-gradient(130deg,#231a3d,#3b2a63);color:#efeaff">
<h2 style="margin:0 0 6px;color:#fff">Arriving as a group? One MPV into London</h2>
<p style="margin:0 0 16px;color:#cfc6e8">Families, student arrivals and event groups from Luton Airport &mdash; one 6&#8211;8 seat vehicle, one fixed fare, booked before you fly.</p>
<div style="display:flex;flex-wrap:wrap;gap:10px">""" + steps + """</div>
<p style="margin:16px 0 8px">""" + chips + """</p>
<p style="margin:14px 0 0"><a href="/booking.html" style="display:inline-block;background:#b79aff;color:#231a3d;padding:12px 26px;border-radius:10px;font-weight:800;text-decoration:none">Price my group trip</a></p>
</section>""")
    return insert("/docker/lutontaxitransfers/html/index.html", "lttmpv1230", block, ["</main>", "<footer"])

# ---------------- 3. GLT: group band on the booking how-to page ----------------
def glt():
    block = ("""<section id="gltmpv1230" style="margin:34px 0;padding:24px;border-radius:14px;background:#fff;border:1.5px solid #e0e0e0;box-shadow:0 8px 24px rgba(0,0,0,.07)">
<div style="display:flex;flex-wrap:wrap;gap:20px;align-items:flex-start">
<div style="flex:2;min-width:260px">
<h2 style="margin:0 0 8px">Booking for 5&#8211;8 people? One MPV, one fixed fare</h2>
<p style="margin:0 0 10px">Group airport transfers work best pre-booked: an MPV or 8-seater takes the whole party and the luggage in one vehicle, at one fixed price agreed when you book. Your driver meets you in arrivals with a name board, with 60 minutes&#8217; free airport waiting and free changes or cancellation up to 24 hours before pickup.</p>
<p style="margin:0">Tell us passengers and bags in step one of the form and the engine prices every vehicle that fits &mdash; from any London airport, station or cruise terminal into town, or on to events at Wembley, the O2 and ExCeL.</p>
</div>
<div style="flex:1;min-width:220px">
<p style="margin:0 0 8px;font-weight:700">Group pickups we cover</p>
<p style="margin:0 0 12px;line-height:2"><a href="/heathrow-airport-transfers.html">Heathrow</a> &middot; <a href="/gatwick-airport-transfers.html">Gatwick</a> &middot; <a href="/stansted-airport-transfers.html">Stansted</a> &middot; <a href="/luton-airport-transfers.html">Luton</a></p>
<a href="/getlondontransfer-booking/" style="display:block;text-align:center;background:#111;color:#fff;padding:13px 10px;border-radius:10px;font-weight:700;text-decoration:none">Price a group booking</a>
<a href="tel:+442088889988" style="display:block;text-align:center;margin-top:8px;padding:12px 10px;border:2px solid #111;border-radius:10px;font-weight:700;text-decoration:none;color:#111">020 8888 9988</a>
</div></div></section>""")
    return insert("/docker/getlondontransfer/html/booking.html", "gltmpv1230", block, ["</main>", "<footer"])

# ---------------- 4. GAT: party-size matcher on the booking page ----------------
def gat():
    det = "".join("""<details style="background:#fff;border:1.5px solid #e8b84b;border-radius:10px;margin:8px 0;padding:4px 14px"><summary style="font-weight:700;padding:8px 0;cursor:pointer">%s</summary><p style="margin:4px 0 12px">%s</p></details>""" % x for x in [
        ("5 or 6 of you, normal luggage", "An MPV takes six passengers with a case each. One fixed fare for the vehicle, confirmed in writing before you travel."),
        ("7 or 8, or a full luggage load", "An 8-seater with a bigger boot keeps the party together &mdash; popular for families joining at North and South terminals on the same booking."),
        ("9 or more, or special kit", "Golf bags, skis, band equipment or a bigger group &mdash; call and we plan the right vehicle or a two-car pickup for the same arrival.")])
    block = ("""<section id="gatmpv1230" style="margin:30px auto;max-width:980px;padding:26px 22px;border-radius:16px;background:#fff7e6;border:2px solid #e8b84b">
<h2 style="margin:0 0 6px;color:#7a5200">Gatwick group pickups: match the vehicle to your party</h2>
<p style="margin:0 0 12px">Open round the clock, with every fare confirmed in writing before you travel. Pick your group size:</p>""" + det + """
<p style="margin:14px 0 0"><a href="/booking/" style="display:inline-block;background:#7a5200;color:#fff;padding:12px 26px;border-radius:999px;font-weight:700;text-decoration:none">Book a group car</a>
<a href="tel:+441737301428" style="display:inline-block;margin-left:10px;padding:12px 24px;border:2px solid #7a5200;border-radius:999px;font-weight:700;color:#7a5200;text-decoration:none">01737 301428</a></p>
</section>""")
    return insert("/docker/gatwick-airporttaxis/site/booking/index.html", "gatmpv1230", block, ["<footer", "</body>"])

# ---------------- 5. ATH: airport chips strip on the booking page ----------------
def ath():
    chips = "".join('<a href="/booking/" style="display:inline-block;background:#1f2937;color:#fbbf6d;padding:9px 18px;border-radius:8px;margin:4px 6px 0 0;text-decoration:none;font-weight:600">%s</a>' % a
                    for a in ["Heathrow", "Gatwick", "Stansted", "Luton", "London City"])
    block = ("""<section id="athmpv1230" style="margin:30px auto;max-width:960px;padding:26px 22px;border-radius:14px;background:#111827;color:#e5e7eb;border-top:4px solid #f59e0b">
<h2 style="margin:0 0 8px;color:#fbbf6d">Group &amp; 8-seater airport transfers into London</h2>
<p style="margin:0 0 10px">Minibus-sized parties travel on one booking: MPVs and 8-seaters with the luggage in the back, a name-board meet in arrivals and 60 minutes&#8217; free airport waiting. One fixed fare for the whole vehicle, from any London airport into town &mdash; hotels, stations, stadiums or straight to the venue.</p>
<p style="margin:0 0 12px">""" + chips + """</p>
<p style="margin:0"><a href="/booking/" style="display:inline-block;background:#f59e0b;color:#111827;padding:12px 26px;border-radius:8px;font-weight:800;text-decoration:none">Price a group transfer</a>
<a href="tel:+442088889988" style="display:inline-block;margin-left:10px;padding:12px 22px;border:2px solid #f59e0b;border-radius:8px;font-weight:700;color:#fbbf6d;text-decoration:none">020 8888 9988</a></p>
</section>""")
    return insert("/docker/airporttaxihire/site/booking/index.html", "athmpv1230", block, ["<footer", "</body>"])

# ---------------- 6. TOTG: SE-England group pills on /book/ ----------------
def totg():
    pills = "".join('<span style="display:inline-block;background:#ffd84d;color:#1a1a1a;border-radius:999px;padding:8px 16px;margin:4px 6px 0 0;font-weight:700">%s</span>' % p
                    for p in ["Kent &#8594; London", "Surrey &#8594; London", "Sussex coast &#8594; London", "Wembley &amp; the O2", "Cruise ports &#8594; hotels"])
    block = ("""<section id="totgmpv1230" style="margin:32px auto;max-width:1000px;padding:26px 22px;border-radius:16px;background:#1a1a1a;color:#f5f5f5">
<h2 style="margin:0 0 8px;color:#ffd84d">Six, seven or eight of you heading into London?</h2>
<p style="margin:0 0 10px">One MPV or 8-seater instead of two cars or a train-and-Tube relay: the whole group and the luggage together from south-east London, Kent, Surrey or Sussex into town &mdash; matches, concerts, airport arrivals and cruise-day pickups &mdash; at one fixed fare agreed when you book.</p>
<p style="margin:0 0 14px">""" + pills + """</p>
<p style="margin:0">Use the booking form above with your passenger and luggage count and every vehicle that fits is priced for the trip.</p>
</section>""")
    return insert("/var/www/taxionthego.co.uk/book/index.html", "totgmpv1230", block, ["</main>", "<footer"])

# ---------------- 7. rushxo: minibus/long-distance strip on homepage ----------------
def rushxo():
    idx = "/var/www/rushxo.co.uk/index.html"
    if not os.path.exists(idx): return {"f": idx, "skip": "missing"}
    s = rd(idx)
    m = re.search(r'tel:(\+?[0-9]+)', s)
    tel = m.group(1) if m else None
    telbtn = ('<a href="tel:%s" style="display:inline-block;margin-left:10px;padding:12px 22px;border:2px solid #0b5fff;border-radius:10px;font-weight:700;color:#0b5fff;text-decoration:none">Call us</a>' % tel) if tel else ""
    book = "/getlondontransfer-booking/" if os.path.isdir("/var/www/rushxo.co.uk/getlondontransfer-booking") else "/contact.html"
    block = ("""<section id="rxmpv1230" style="margin:32px auto;max-width:1050px;padding:26px 22px;border-radius:16px;border:2px solid #0b5fff;background:#f2f7ff">
<h2 style="margin:0 0 8px;color:#0b3fa6">Minibus &amp; MPV airport transfers &mdash; groups and long distance</h2>
<p style="margin:0 0 10px">8-seater taxi to the airport, MPV taxi to Heathrow, a group airport transfer into London or a long-distance run between cities &mdash; one vehicle sized to the party, one fixed fare for the whole car, agreed when you book.</p>
<p style="margin:0 0 12px">Flight tracking and a name-board meet on airport pickups; luggage space planned from your booking, with child seats on request.</p>
<p style="margin:0"><a href=\"""" + book + """\" style="display:inline-block;background:#0b5fff;color:#fff;padding:12px 26px;border-radius:10px;font-weight:800;text-decoration:none">Get a group quote</a>""" + telbtn + """</p>
</section>""")
    return insert(idx, "rxmpv1230", block, ["</main>", "<footer"])

# ---------------- 8. HLT dedicated MPV page ----------------
def hlt_page():
    root = "/docker/heathrowlicensedtaxis/html"
    donor = os.path.join(root, "heathrow-to-the-o2", "index.html")
    outd = os.path.join(root, "heathrow-mpv-taxi")
    outp = os.path.join(outd, "index.html")
    if os.path.exists(outp): return {"f": "hlt-mpv-page", "skip": "exists"}
    s = rd(donor)
    mi = s.find("<main"); mi = s.find(">", mi) + 1
    fi = s.find("<footer")
    head, tail = s[:mi], s[fi:]
    # clean head of O2-specific LD + metas
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', "", head, flags=re.S)
    T = "Heathrow MPV Taxi | 6 &amp; 8 Seater Fixed Fares into London | 24/7"
    D = "MPV taxi to and from Heathrow: 6-seat MPVs and 8-seaters at fixed per-car fares into London. Flight tracking, name-board meet, luggage space planned. 24/7."
    head = re.sub(r"<title>.*?</title>", "<title>%s</title>" % T, head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + D + m.group(2), head, count=1)
    for pr in ("og:title", "twitter:title"):
        head = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + T + m.group(2), head)
    for pr in ("og:description", "twitter:description"):
        head = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + D + m.group(2), head)
    head = head.replace("/heathrow-to-the-o2/", "/heathrow-mpv-taxi/")
    head = re.sub(r"Heathrow to The O2 Taxi", "Heathrow MPV Taxi", head)
    head = head.replace("The O2", "")
    cards = []
    for slug, lbl in [("waterloo", "Waterloo Station"), ("charing-cross", "Charing Cross"), ("marylebone", "Marylebone"),
                      ("british-museum", "British Museum"), ("madame-tussauds", "Madame Tussauds"),
                      ("the-o2", "The O2 Arena"), ("excel-london", "ExCeL London")]:
        v = hlt_v(slug)
        if not v.get("mpv"): continue
        cards.append("""<div style="background:#101a2e;border:1px solid #2a3a5c;border-radius:14px;padding:18px">
<p style="margin:0;font-weight:800;color:#ffd166">Heathrow &#8594; %s</p>
<p style="margin:10px 0 0;font-size:.95rem;color:#c9d6ef">MPV (6 seats) <strong style="color:#fff">from &#163;%d</strong><br>8&#8211;9 seater <strong style="color:#fff">from &#163;%d</strong><br><span style="color:#8fa3c8">saloon from &#163;%d</span></p>
<p style="margin:12px 0 0"><a href="/heathrow-to-%s/" style="color:#ffd166">Route details &#8594;</a></p></div>""" % (lbl, v["mpv"], v["nine"], v["saloon"], slug))
    faqs = [
     ("How many people fit in an MPV from Heathrow?", "Our MPVs take up to six passengers with four cases; the 8-9 seater takes up to eight passengers with a bag each. Tell us the headcount and luggage when booking and we size the vehicle to the party."),
     ("Is the MPV fare per person or per vehicle?", "Per vehicle. One fixed price for the whole car, agreed when you book and confirmed in writing - eight sharing often pay less each than separate cars or rail tickets."),
     ("Do you meet groups in arrivals?", "Yes. The driver tracks the flight, waits in arrivals with a name board and helps load the luggage."),
     ("Can you take a group on to an event or another city?", "Yes. Stadiums, arenas, cruise connections and long-distance runs are all priced the same way - one fixed fare for the vehicle, agreed before you travel."),
    ]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://heathrowlicensedtaxis.co.uk/"},
            {"@type": "ListItem", "position": 2, "name": "Heathrow MPV Taxi", "item": "https://heathrowlicensedtaxis.co.uk/heathrow-mpv-taxi/"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]},
        ensure_ascii=False)
    vis_faq = "".join("<section><h3>%s</h3><p>%s</p></section>" % (q, a.replace(" - ", " &mdash; ")) for q, a in faqs)
    main = ("""<!--hltmpv1230-page--><div style="max-width:1050px;margin:0 auto;padding:110px 20px 48px">
<nav style="font-size:.9rem;margin:0 0 14px"><a href="/">Home</a> &#8250; <a href="/heathrow-destinations/">Destinations</a> &#8250; Heathrow MPV Taxi</nav>
<h1>Heathrow MPV Taxi &mdash; 6 &amp; 8 Seater Transfers into London</h1>
<p>Six people and a luggage trolley do not fit in one saloon. Our MPV taxi to and from Heathrow puts the whole party &mdash; families, touring groups, crews and friends on a weekend &mdash; in one vehicle at one fixed per-car fare, agreed when you book and confirmed in writing.</p>
<p>Your driver tracks the flight, meets the group in arrivals with a name board and loads the cases, then heads into London &mdash; hotels, stations for onward trains, museums or straight to the venue doors.</p>
<section><h2>MPV &amp; 8-seater fares from Heathrow</h2>
<p>Live fares from our booking engine &mdash; each is the fixed price for the whole vehicle:</p>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:16px 0">""" + "".join(cards) + """</div>
<p><a class="btn sol" href="/booking/">Price your group trip</a> <a class="btn out" href="tel:+442033940595">Call +44 20 3394 0595</a></p></section>
<section><h2>Who books the big cars</h2>
<p>Families landing long-haul with buggies and car seats (child seats on request). Groups into town for a show at The O2 or an exhibition at ExCeL. Sports clubs and stag or hen parties keeping everyone together. Arrivals catching onward trains at Waterloo, Charing Cross or Marylebone, where one vehicle beats shepherding eight people through the Tube with luggage.</p></section>
<section><h2>Luggage, planned before you fly</h2>
<p>Tell us passengers and bags when you book: the MPV carries six passengers with four cases, the 8&#8211;9 seater takes eight with a bag each, and for more kit &mdash; golf bags, skis, instruments &mdash; we plan the vehicle around it. Nothing balanced on laps, nothing left to chance at the kerb.</p></section>
<section><h2>Your questions answered</h2>""" + vis_faq + """</section>
<section><h2>Related</h2><ul>
<li><a href="/heathrow-to-waterloo/">Heathrow to Waterloo taxi</a></li>
<li><a href="/heathrow-to-the-o2/">Heathrow to The O2 taxi</a></li>
<li><a href="/heathrow-to-excel-london/">Heathrow to ExCeL London taxi</a></li>
<li><a href="/heathrow-destinations/">All Heathrow destinations</a></li></ul></section>
</div></main>""")
    page = head + main + tail
    page = page.replace("</head>", '<script type="application/ld+json">%s</script></head>' % ld, 1)
    if APPLY:
        os.makedirs(outd, exist_ok=True)
        io.open(outp, "w", encoding="utf-8", errors="surrogateescape").write(page)
        sm = os.path.join(root, "sitemap.xml"); t = rd(sm)
        if "/heathrow-mpv-taxi/" not in t:
            t = t.replace("</urlset>", "<url><loc>https://heathrowlicensedtaxis.co.uk/heathrow-mpv-taxi/</loc></url>\n</urlset>")
            io.open(sm, "w", encoding="utf-8").write(t)
        # hub link
        hub = os.path.join(root, "heathrow-destinations", "index.html"); h = rd(hub)
        if "heathrow-mpv-taxi" not in h and 'id="hltgaps1230"' in h:
            h = h.replace('<section id="hltgaps1230"><h2>More destinations</h2>',
                '<section id="hltgaps1230"><p><strong>Travelling as a group?</strong> See <a href="/heathrow-mpv-taxi/">MPV &amp; 8-seater fares into London</a>.</p><h2>More destinations</h2>', 1)
            io.open(hub, "w", encoding="utf-8", errors="surrogateescape").write(h)
    return {"f": "hlt-mpv-page", "bytes": len(page), "cards": len(cards), "applied": APPLY}

# ---------------- 9. WFC NYE landing page ----------------
def wfc_nye():
    root = "/var/www/woodfordchauffeurcars.co.uk"
    donor = os.path.join(root, "how-much-is-a-taxi-to-gatwick.html")
    slug = "new-years-eve-taxi-london.html"
    outp = os.path.join(root, slug)
    if os.path.exists(outp): return {"f": slug, "skip": "exists"}
    s = rd(donor)
    T = "New Year&#8217;s Eve Taxi London | Pre-Book a Fixed-Fare NYE Car | Woodford"
    Tp = "New Year's Eve Taxi London | Pre-Book a Fixed-Fare NYE Car | Woodford"
    D = "Pre-book your New Year's Eve taxi in London, Kent or Essex: one fixed fare agreed in advance, no surge, meet and greet on airport pickups. Book your NYE car early."
    s = re.sub(r"<title>.*?</title>", "<title>%s</title>" % T, s, count=1, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + D + m.group(2), s, count=1)
    for pr in ("og:title", "twitter:title"):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + Tp + m.group(2), s)
    for pr in ("og:description", "twitter:description"):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + D + m.group(2), s)
    s = s.replace("how-much-is-a-taxi-to-gatwick.html", slug)
    s = re.sub(r"<h1>.*?</h1>", "<h1>New Year&#8217;s Eve Taxi in London: Pre-Book a Fixed Fare</h1>", s, count=1, flags=re.S)
    faqs = [
     ("Can I still pre-book a taxi for New Year's Eve?", "Book as early as you can - New Year slots are planned in advance and fill quickly. Send the booking online or call and we confirm whether a car is available for your time."),
     ("Is there surge pricing on New Year's Eve?", "Not on a pre-booked fixed fare. The price is agreed when you book and confirmed before you travel, whatever the night is doing."),
     ("Can a group travel together on NYE?", "Yes. An MPV or 8-seater takes six to eight passengers in one vehicle at one fixed fare - the simplest way to keep a party together between dinner, the fireworks and home."),
     ("Do you cover New Year's Day airport pickups?", "Yes. January 1 flights are met like any other: we track the flight, meet you in arrivals and the fare is agreed in advance."),
    ]
    body = ("""<p class="ey">Your guide</p><h2>New Year&#8217;s Eve Taxi in London: Pre-Book a Fixed Fare</h2>
<p>On New Year&#8217;s Eve the apps surge and the ranks queue round the block. A pre-booked car works the other way round: you set the pickup time, the fare is agreed in advance for the whole vehicle, and the driver is assigned before the night begins &mdash; across London, Kent and Essex.</p>
<h2>How NYE bookings work</h2>
<p>Book online or by phone with your pickup, destination and time. The fixed fare is confirmed in writing before you travel &mdash; no meter, no surge, no renegotiation at 1am. For airport trips on 31 December or 1 January we track the flight and meet you in arrivals with a name board.</p>
<p style='margin:16px 0'><a class='btn' href='/booking/'>Pre-book your NYE car</a> <a class='btn' href='tel:+442036678510' style='margin-left:8px'>Call 020 3667 8510</a></p>
<h2>Groups on New Year&#8217;s Eve</h2>
<p>Six or eight of you between dinner, the fireworks and home? One MPV or 8-seater keeps the party together at one per-vehicle fare &mdash; see <a href="/fleet.html">the fleet</a> for sizes, and add child seats on request for family nights.</p>
<h2>Airport runs over New Year</h2>
<p>Flying out on the 31st or landing on the 1st? Fares to <a href="/how-much-is-a-taxi-to-heathrow.html">Heathrow</a>, <a href="/how-much-is-a-taxi-to-gatwick.html">Gatwick</a> and <a href="/how-much-is-a-taxi-to-luton.html">Luton</a> are fixed per car and agreed at booking; holiday pickups are planned in advance so an early-hours flight still has its driver.</p>
<h2>Plan the night, not the ride home</h2>
<p>Tell us the venue and a realistic end time. If the party runs on, call us as soon as you know and we move the pickup where we can &mdash; and the agreed fare does not change with the clock.</p>""")
    i = s.find('<section class="sc"><div class="w">')
    j = s.find("</section>", i)
    if i < 0 or j < 0: return {"f": slug, "skip": "no-sc"}
    vis = "<h2>Questions about New Year bookings</h2>" + "".join(
        "<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in faqs)
    s = s[:i] + '<section class="sc"><div class="w">' + body + vis + "</div>" + s[j:]
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        c = m.group(1)
        if '"FAQPage"' not in c: continue
        try:
            st = c.find("{")
            ld, end = json.JSONDecoder().raw_decode(c[st:])
            if ld.get("@type") == "FAQPage":
                new = json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                    "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}, ensure_ascii=False)
                s = s.replace(c[st:st+end], new, 1)
                break
        except Exception:
            pass
    hpos = s.find("</h1>"); spos = s.find('<section class="sc">')
    if 0 < hpos < spos:
        s = s[:hpos] + s[hpos:spos].replace("Gatwick", "London") + s[spos:]
    if APPLY:
        io.open(outp, "w", encoding="utf-8", errors="surrogateescape").write(s)
        sm = os.path.join(root, "sitemap.xml"); t = rd(sm)
        if slug not in t:
            t = t.replace("</urlset>", "<url><loc>https://www.woodfordchauffeurcars.co.uk/%s</loc></url>\n</urlset>" % slug)
            io.open(sm, "w", encoding="utf-8").write(t)
    return {"f": slug, "bytes": len(s), "applied": APPLY}

def main():
    for fn in (lt247, ltt, glt, gat, ath, totg, rushxo, hlt_page, wfc_nye):
        try: OUT.append(fn())
        except Exception as e: OUT.append({"f": fn.__name__, "error": str(e)})
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in OUT: lg.write(json.dumps(o) + "\n")
    print(json.dumps(OUT, indent=0))

if __name__ == "__main__":
    main()
