#!/usr/bin/env python3
# mpvarea2-1230: the five approved MPV/8-seater area pages (after the LTT sample):
#   Banbury (Oxon/Northants/Warks, engine fares, 60-min wait published by its engine)
#   HLT (Berks/Hants/Dorset, engine fares)
#   GAT (Kent/Sussex/Surrey, CTA-led: no quote API) + taxi-side airport-logistics keywords
#   WFC (Essex/Suffolk/Cambs/Norfolk, chauffeur wording, NO minibus claims, published fares reused)
#   Rushxo (Birmingham/Bristol/Leicester/Nottingham/Cardiff, published fares reused)
# Plus: WFC best-london page gets the chauffeur-vs-taxi airport comparison section (meet & greet
# name-board cluster lives on WFC; rank/pickup-zone cluster lives on GAT; fees-in-writing on HLT/GAT).
# Max 8 passengers everywhere. Backups to /root/px/mpvarea1230bak/. Sitemaps updated.
import glob, io, json, os, re, shutil, subprocess, sys, time

APPLY = "--apply" in sys.argv
BAK = "/root/px/mpvarea1230bak"
LOG = "/root/px/mpvarea2-1230.jsonl"
OUT = []

def rd(p): return io.open(p, encoding="utf-8", errors="surrogateescape").read()
def wv(p, s):
    if APPLY: io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
def bak(p):
    if APPLY:
        os.makedirs(BAK, exist_ok=True)
        shutil.copy2(p, os.path.join(BAK, p.replace("/", "_")))

def faq_ld(base, slug, crumb, faqs):
    return json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": base + "/"},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": base + "/" + slug}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]}, ensure_ascii=False)

def head_swap(head, title, desc, oldslug, newslug, ld):
    head = re.sub(r"<title>.*?</title>", "<title>%s</title>" % title, head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), head, count=1)
    head = re.sub(r'(<meta content=")[^"]*(" name="description")', lambda m: m.group(1) + desc + m.group(2), head, count=1)
    head = head.replace(oldslug, newslug)
    for pr in ("og:title", "twitter:title"):
        head = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + title.replace("&amp;", "&") + m.group(2), head)
    for pr in ("og:description", "twitter:description"):
        head = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + desc + m.group(2), head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', "", head, flags=re.S)
    return head.replace("</head>", '<script type="application/ld+json">%s</script></head>' % ld, 1)

def add_sitemap(root, base, path):
    sm = os.path.join(root, "sitemap.xml")
    if not os.path.exists(sm): return False
    t = rd(sm)
    if path in t: return False
    bak(sm)
    wv(sm, t.replace("</urlset>", "<url><loc>%s%s</loc></url>\n</urlset>" % (base, path)))
    return True

JSQ = ("let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>{"
       "fetch('http://127.0.0.1:3000/api/quote',{method:'POST',"
       "headers:{'content-type':'application/json'},body:d})"
       ".then(r=>r.text()).then(t=>console.log(t)).catch(e=>console.log('{}'));});")

def dock(container, body):
    r = subprocess.run(["docker", "exec", "-i", container, "node", "-e", JSQ],
                       input=json.dumps(body).encode(), capture_output=True, timeout=60)
    try: return json.loads(r.stdout.decode().strip() or "{}")
    except Exception: return {}

def scan_min_fare(path):
    try:
        m = re.findall(r"from \u00a3(\d+)", rd(path))
        return min(int(x) for x in m) if m else None
    except Exception:
        return None

# ---------------- Banbury ----------------
def banbury():
    ROOT = "/docker/banburytaxis/site"; BASE = "https://banburytaxis.com"
    # figure base domain from sitemap
    smt = rd(os.path.join(ROOT, "sitemap.xml"))
    mm = re.search(r"<loc>(https://[^/<]+)", smt)
    if mm: BASE = mm.group(1)
    slug = "mpv-8-seater-taxi-oxfordshire-northamptonshire-warwickshire"
    outd = os.path.join(ROOT, slug)
    if os.path.exists(outd): return {"site": "banbury", "skip": "exists"}
    rows = []
    for frm, to in [("Banbury", "Central London"), ("Banbury", "Heathrow Airport"),
                    ("Bicester", "Heathrow Airport"), ("Daventry", "Central London"),
                    ("Leamington Spa", "Heathrow Airport")]:
        q = dock("banburytaxis-booking", {"from": {"text": frm}, "to": {"text": to}, "pax": "6",
                 "date": "2027-01-13", "time": "10:00", "ret": False, "childSeats": "0"})
        time.sleep(2.5)
        vs = {v.get("id"): v.get("price") for v in q.get("vehicles", []) if v.get("price")}
        names = {v.get("id"): (v.get("seats"), v.get("name")) for v in q.get("vehicles", [])}
        mpv = None; eight = None
        for vid, (seats, nm) in names.items():
            if not vs.get(vid): continue
            if seats and 5 <= seats <= 6 and mpv is None: mpv = vs[vid]
            if seats and 7 <= seats <= 8 and eight is None: eight = vs[vid]
        if mpv: rows.append((frm, to, mpv, eight))
    if len(rows) < 3: return {"site": "banbury", "skip": "only-%d-fares" % len(rows)}
    donor = rd(os.path.join(ROOT, "nye-group-minibus-hire-banbury", "index.html"))
    h1 = donor.find("<h1"); foot = donor.find("<footer")
    if h1 < 0 or foot < 0: return {"site": "banbury", "skip": "donor-markers"}
    T = "MPV &amp; 8-Seater Taxi in Oxfordshire, Northamptonshire &amp; Warwickshire | Banbury Taxis"
    D = ("Group travel from Banbury, Bicester, Daventry and Leamington: MPVs and 8-seaters to London "
         "and the airports at one fixed per-vehicle fare, with 60 minutes' free airport waiting.")
    faqs = [
     ("How many passengers can travel together?", "Up to eight passengers in our 8-seater, with an MPV for six - tell us the headcount and luggage and we size the vehicle to the party."),
     ("Is the price per person?", "No - one fixed price for the whole vehicle, worked out before you book. Groups sharing usually pay far less each than separate cars or peak rail tickets."),
     ("Do you wait at the airport if the flight is late?", "Yes. Airport pickups include 60 minutes of free waiting after landing, and we track the flight so the driver arrives for the real landing time."),
     ("Which areas do you cover?", "All of Oxfordshire, Northamptonshire and Warwickshire - Banbury, Bicester, Brackley, Daventry, Towcester, Southam, Leamington, Warwick, Stratford and the villages between."),
    ]
    tr = "".join("<tr><td>%s &#8594; %s</td><td><b>from &#163;%d</b></td><td>%s</td></tr>" %
                 (f, t, m, ("from &#163;%d" % e) if e else "ask") for f, t, m, e in rows)
    body = ("""<div style="max-width:960px;margin:0 auto;padding:28px 18px 44px">
<h1>MPV &amp; 8-Seater Taxi across Oxfordshire, Northamptonshire &amp; Warwickshire</h1>
<p>Six, seven or eight travelling together? One MPV or 8-seater takes the whole group and the luggage at one fixed fare for the vehicle, priced before you book &mdash; to London, every airport, and anywhere across the three counties, 24/7.</p>
<section><h2>Example group fares from our booking engine</h2>
<p>Live from-fares for a weekday pickup &mdash; each is the price for the whole vehicle:</p>
<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;min-width:430px">
<thead><tr style="background:#14532d;color:#fff"><th style="padding:10px;text-align:left">Journey</th><th style="padding:10px">MPV (6)</th><th style="padding:10px">8-seater</th></tr></thead>
<tbody>""" + tr + """</tbody></table></div>
<style>#bnbmpv td{padding:9px 10px;border-bottom:1px solid #d8e8dd;text-align:center}#bnbmpv td:first-child{text-align:left}
@media(max-width:600px){h1{font-size:1.4rem}a.bnbbtn{display:block;text-align:center}}</style>
<p style="margin:14px 0 0"><a class="bnbbtn" href="/" style="display:inline-block;background:#14532d;color:#fff;padding:13px 26px;border-radius:999px;font-weight:700;text-decoration:none">Get your group price</a>
<a class="bnbbtn" href="tel:+441865954060" style="display:inline-block;margin-left:8px;padding:12px 24px;border:2px solid #14532d;border-radius:999px;font-weight:700;color:#14532d;text-decoration:none">Call 01865 954060</a></p></section>
<section><h2>Airport runs with the clock on your side</h2>
<p>Airport pickups include 60 minutes of free waiting after landing and the driver follows the real arrival time, so a slow bag carousel costs the group nothing. Drop-offs go right to the terminal, with the fare agreed before you set off.</p></section>
<section><h2>Who books the big cars here</h2>
<p>Families flying from Heathrow or Birmingham with child seats on request. Race-day groups for Silverstone. Wedding parties moving between venues across the shires. Work teams heading to London for the day &mdash; one vehicle, one price, one receipt.</p></section>
<section><h2>Your questions answered</h2>""" + "".join("<h3>%s</h3><p>%s</p>" % (q, a.replace(" - ", " &mdash; ")) for q, a in faqs) + """</section>
<section id="bnbmpv"><h2>More group reading</h2><p><a href="/blog/group-travel-minibus-vs-train-tickets/">Group travel: private vehicle vs train tickets</a> &middot; <a href="/nye-group-minibus-hire-banbury/">New Year group hire</a></p></section>
</div>""")
    ld = faq_ld(BASE, slug + "/", "MPV & 8-Seater - Oxon, Northants & Warks", faqs)
    head = head_swap(donor[:h1], T, D, "nye-group-minibus-hire-banbury", slug, ld)
    page = head + body + "\n" + donor[foot:]
    if APPLY:
        os.makedirs(outd, exist_ok=True)
        io.open(os.path.join(outd, "index.html"), "w", encoding="utf-8", errors="surrogateescape").write(page)
    add_sitemap(ROOT, BASE, "/%s/" % slug)
    # hub link from the NYE page
    hub = os.path.join(ROOT, "nye-group-minibus-hire-banbury", "index.html")
    h = rd(hub)
    if slug not in h:
        bak(hub)
        wv(hub, h.replace("<footer", '<p style="max-width:960px;margin:16px auto;padding:12px 16px;background:#e9f5ee;border-radius:10px">Year-round group travel: <a href="/%s/">MPV &amp; 8-seater fares across Oxfordshire, Northamptonshire &amp; Warwickshire</a>.</p><footer' % slug, 1))
    return {"site": "banbury", "page": slug, "rows": len(rows), "bytes": len(page), "applied": APPLY}

# ---------------- HLT ----------------
def hlt():
    ROOT = "/docker/heathrowlicensedtaxis/html"; BASE = "https://heathrowlicensedtaxis.co.uk"
    slug = "heathrow-mpv-berkshire-hampshire-dorset"
    outd = os.path.join(ROOT, slug)
    if os.path.exists(outd): return {"site": "hlt", "skip": "exists"}
    LHR = {"id": "lhr", "label": "Heathrow Airport (LHR)", "lat": 51.47, "lng": -0.4543}
    rows = []
    for name, la, lo in [("Reading", 51.4543, -0.9781), ("Basingstoke", 51.2665, -1.0924),
                         ("Winchester", 51.0632, -1.308), ("Southampton", 50.9097, -1.4044),
                         ("Bournemouth", 50.7192, -1.8808)]:
        q = dock("hlt-booking", {"journeys": [{"pickup": LHR, "dropoff": {"id": "g1", "label": name, "lat": la, "lng": lo},
                 "date": "2027-01-13", "time": "10:00"}], "return": False, "adults": 6, "children": 0, "bags": 4, "childSeats": 0})
        time.sleep(2.5)
        v = {x.get("key"): x.get("fare") for x in q.get("vehicles", []) if x.get("fare")}
        if v.get("mpv"): rows.append((name, v["mpv"], v.get("nine")))
    if len(rows) < 3: return {"site": "hlt", "skip": "only-%d" % len(rows)}
    donor = rd(os.path.join(ROOT, "heathrow-mpv-taxi", "index.html"))
    mi_ = donor.find("<main"); mi_ = donor.find(">", mi_) + 1
    foot = donor.find("<footer")
    T = "Heathrow MPV to Berkshire, Hampshire &amp; Dorset | 6 &amp; 8 Seater Fixed Fares"
    D = ("MPV and 8-seater transfers from Heathrow to Reading, Basingstoke, Winchester, Southampton "
         "and Bournemouth: one fixed per-car fare, flight tracking and a name-board meet. 24/7.")
    faqs = [
     ("How much is an MPV from Heathrow to Hampshire or Dorset?", "Live engine fares: " + "; ".join("Heathrow to %s from \u00a3%d (MPV)" % (n, m) for n, m, e in rows) + ". Each is the fixed price for the whole vehicle."),
     ("Do you meet groups in arrivals?", "Yes. The driver tracks the flight, waits in arrivals with a name board and helps load the luggage - and the fixed fare is confirmed in writing, with airport charges shown in your quote rather than added at the end."),
     ("How many people fit?", "Up to six in the MPV with four cases, up to eight in the 8-9 seater with a bag each. Tell us the headcount and bags when booking."),
    ]
    cards = "".join("""<div style="background:#101a2e;border:1px solid #2a3a5c;border-radius:14px;padding:18px">
<p style="margin:0;font-weight:800;color:#ffd166">Heathrow &#8594; %s</p>
<p style="margin:10px 0 0;font-size:.95rem;color:#c9d6ef">MPV (6 seats) <strong style="color:#fff">from &#163;%d</strong>%s</p></div>""" %
        (n, m, ("<br>8&#8211;9 seater <strong style='color:#fff'>from &#163;%d</strong>" % e) if e else "") for n, m, e in rows)
    body = ("""<!--hltmpv2-1230--><div style="max-width:1050px;margin:0 auto;padding:110px 20px 48px">
<nav style="font-size:.9rem;margin:0 0 14px"><a href="/">Home</a> &#8250; <a href="/heathrow-mpv-taxi/">Heathrow MPV taxi</a> &#8250; Berkshire, Hampshire &amp; Dorset</nav>
<h1>Heathrow MPV &amp; 8-Seater &mdash; Berkshire, Hampshire &amp; Dorset</h1>
<p>Landing at Heathrow with a group bound for the south and south-west? One MPV or 8-seater takes the whole party and the luggage down the M3 or M4 in one vehicle, at one fixed fare agreed when you book and confirmed in writing &mdash; airport charges shown in the quote, not added at the end of the ride.</p>
<section><h2>Group fares from the booking engine</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:16px 0">""" + cards + """</div>
<p><a class="btn sol" href="/booking/">Price your group trip</a> <a class="btn out" href="tel:+442033940595">Call +44 20 3394 0595</a></p></section>
<section><h2>Arrivals, handled like a group booking should be</h2>
<p>The driver tracks the flight and waits in arrivals with a name board &mdash; no walking the party and the trolleys out to a pickup zone. Cases are loaded for you, child seats come fitted on request, and the route south is planned before you land.</p></section>
<section><h2>Who travels this way</h2>
<p>Cruise groups connecting to Southampton. University drop-offs at Reading, Winchester and Bournemouth. Families heading home to Hampshire after a long-haul landing. Crews and teams with kit &mdash; one vehicle, one fixed price for all of it.</p></section>
<section><h2>Your questions answered</h2>""" + "".join("<h3>%s</h3><p>%s</p>" % (q, a.replace(" - ", " &mdash; ")) for q, a in faqs) + """</section>
<section><h2>Related</h2><ul><li><a href="/heathrow-mpv-taxi/">Heathrow MPV &amp; 8-seater into London</a></li><li><a href="/heathrow-to-southampton/">Heathrow to Southampton taxi</a></li><li><a href="/heathrow-destinations/">All Heathrow destinations</a></li></ul></section>
</div></main>""")
    ld = faq_ld(BASE, slug + "/", "Heathrow MPV - Berks, Hants & Dorset", faqs)
    head = head_swap(donor[:mi_], T, D, "heathrow-mpv-taxi", slug, ld)
    page = head + body + "\n" + donor[foot:]
    # drop dead related link if target missing
    if not os.path.isdir(os.path.join(ROOT, "heathrow-to-southampton")):
        page = page.replace('<li><a href="/heathrow-to-southampton/">Heathrow to Southampton taxi</a></li>', "")
    if APPLY:
        os.makedirs(outd, exist_ok=True)
        io.open(os.path.join(outd, "index.html"), "w", encoding="utf-8", errors="surrogateescape").write(page)
    add_sitemap(ROOT, BASE, "/%s/" % slug)
    # crosslink from the London MPV page
    other = os.path.join(ROOT, "heathrow-mpv-taxi", "index.html")
    o = rd(other)
    if slug not in o:
        bak(other)
        wv(other, o.replace('<li><a href="/heathrow-destinations/">All Heathrow destinations</a></li>',
            '<li><a href="/%s/">MPV to Berkshire, Hampshire &amp; Dorset</a></li><li><a href="/heathrow-destinations/">All Heathrow destinations</a></li>' % slug, 1))
    return {"site": "hlt", "page": slug, "rows": len(rows), "bytes": len(page), "applied": APPLY}

# ---------------- GAT ----------------
def gat():
    ROOT = "/docker/gatwick-airporttaxis/site"; BASE = "https://gatwick-airporttaxis.com"
    slug = "mpv-8-seater-taxi-kent-sussex-surrey.html"
    outp = os.path.join(ROOT, slug)
    if os.path.exists(outp): return {"site": "gat", "skip": "exists"}
    donor = rd(os.path.join(ROOT, "nye-group-minibus-hire-gatwick.html"))
    h1 = donor.find("<h1"); foot = donor.find("<footer")
    if h1 < 0 or foot < 0: return {"site": "gat", "skip": "donor-markers"}
    T = "MPV &amp; 8-Seater Taxi for Kent, Sussex &amp; Surrey | Gatwick Airport Taxis"
    D = ("Group transfers across Kent, Sussex and Surrey: MPVs and 8-seaters to and from Gatwick with "
         "the fare confirmed in writing before you travel. Open round the clock.")
    faqs = [
     ("Where does the driver meet a group at Gatwick?", "Pre-booked pickups are met rather than queued for: tell us the flight and the driver plans around the real landing time at North or South Terminal. With a rank taxi or app car you typically walk the group and the trolleys out to the rank or a designated pickup zone."),
     ("Are Gatwick drop-off charges extra?", "Your fare is confirmed in writing before you travel, and the quote states what is included - unlike a metered ride, nothing is bolted on at the end of the journey."),
     ("How many can travel together?", "Up to eight passengers with luggage in the 8-seater, six in an MPV. One fixed fare for the whole vehicle."),
     ("Which towns do you cover?", "All three counties - Crawley, Horley, Horsham, East Grinstead, Redhill, Reigate, Tunbridge Wells, Sevenoaks, Guildford, Brighton and the villages between, round the clock."),
    ]
    body = ("""<div style="max-width:960px;margin:0 auto;padding:28px 18px 44px">
<h1>MPV &amp; 8-Seater Taxi across Kent, Sussex &amp; Surrey</h1>
<p>A group heading to or from Gatwick travels best in one vehicle: an MPV for six or an 8-seater with the luggage behind, at one fare confirmed in writing before you travel &mdash; open round the clock.</p>
<section style="margin:22px 0;padding:20px 22px;border-radius:14px;background:#fff7e6;border:2px solid #e8b84b">
<h2 style="margin:0 0 8px;color:#7a5200">Pre-booked vs the rank, with a group in tow</h2>
<p style="margin:0 0 8px">At the airport the difference is practical. Pre-booked: the driver plans around the real landing time and the whole party loads at once &mdash; the fare was fixed in writing when you booked. Rank or app car: you typically wheel the trolleys out to the taxi rank or a designated pickup zone, waiting time can tick up after a short grace period, and airport fees are often added to the final bill rather than shown upfront.</p>
<p style="margin:0"><a href="/booking/" style="display:inline-block;background:#7a5200;color:#fff;padding:12px 26px;border-radius:999px;font-weight:700;text-decoration:none">Book a group car</a>
<a href="tel:+441737301428" style="display:inline-block;margin-left:10px;padding:12px 24px;border:2px solid #7a5200;border-radius:999px;font-weight:700;color:#7a5200;text-decoration:none">01737 301428</a></p></section>
<section><h2>One vehicle, the whole county run</h2>
<p>Airport runs from Crawley, Horsham and Brighton; stations and ports; wedding and event parties moving around the three counties; school and sports groups with kit. Tell us the headcount and bags and the vehicle is sized to the party &mdash; child seats on request.</p></section>
<section><h2>Your questions answered</h2>""" + "".join("<h3>%s</h3><p>%s</p>" % (q, a.replace(" - ", " &mdash; ")) for q, a in faqs) + """</section>
<section><h2>More group reading</h2><p><a href="/nye-group-minibus-hire-gatwick.html">New Year group hire at Gatwick</a> &middot; <a href="/booking/">Book online</a></p></section>
<style>@media(max-width:600px){h1{font-size:1.4rem}a[href='/booking/']{display:block;text-align:center;margin:6px 0}}</style>
</div>""")
    ld = faq_ld(BASE, slug, "MPV & 8-Seater - Kent, Sussex & Surrey", faqs)
    head = head_swap(donor[:h1], T, D, "nye-group-minibus-hire-gatwick.html", slug, ld)
    page = head + body + "\n" + donor[foot:]
    if APPLY:
        io.open(outp, "w", encoding="utf-8", errors="surrogateescape").write(page)
    add_sitemap(ROOT, BASE, "/" + slug)
    hub = os.path.join(ROOT, "nye-group-minibus-hire-gatwick.html")
    h = rd(hub)
    if slug not in h:
        bak(hub)
        wv(hub, h.replace("<footer", '<p style="max-width:960px;margin:16px auto;padding:12px 16px;background:#fff7e6;border-radius:10px">Year-round group travel: <a href="/%s">MPV &amp; 8-seater taxi across Kent, Sussex &amp; Surrey</a>.</p><footer' % slug, 1))
    return {"site": "gat", "page": slug, "bytes": len(page), "applied": APPLY}

# ---------------- WFC ----------------
def wfc():
    ROOT = "/var/www/woodfordchauffeurcars.co.uk"; BASE = "https://www.woodfordchauffeurcars.co.uk"
    slug = "mpv-chauffeur-essex-east-anglia.html"
    outp = os.path.join(ROOT, slug)
    res = {"site": "wfc"}
    if not os.path.exists(outp):
        rows = []
        for town, pat in [("Chelmsford", "chelmsford-to-*.html"), ("Colchester", "colchester-to-*.html"),
                          ("Cambridge", "cambridge-to-*.html"), ("Norwich", "norwich-to-*.html"),
                          ("Ipswich", "ipswich-to-*.html")]:
            best = None
            for f in glob.glob(os.path.join(ROOT, pat)):
                if ".bak" in f: continue
                v = scan_min_fare(f)
                if v and (best is None or v < best[0]): best = (v, os.path.basename(f))
            if best: rows.append((town, best[0], best[1]))
        if len(rows) >= 3:
            donor = rd(os.path.join(ROOT, "how-much-is-a-taxi-to-gatwick.html"))
            T = "MPV Chauffeur for Essex, Suffolk, Cambridgeshire &amp; Norfolk | Woodford"
            D = ("Group chauffeur travel across Essex and East Anglia: MPVs seating up to eight with luggage, "
                 "one fixed per-vehicle fare agreed at booking, meet and greet on airport journeys.")
            faqs = [
             ("How many passengers can one vehicle take?", "Our MPVs seat up to eight passengers with luggage. Tell us the headcount and bags and we match the vehicle to the party, with child seats on request."),
             ("Is the fare per person?", "No - one fixed fare for the whole vehicle, agreed when you book, with card payment and a VAT receipt if you need one."),
             ("Do you cover the whole of East Anglia?", "Yes - Essex, Suffolk, Cambridgeshire and Norfolk, from Chelmsford and Colchester up to Cambridge, Ipswich and Norwich, for airports, cruise ports and London."),
             ("How does an airport pickup work?", "Your chauffeur tracks the flight, meets the group in arrivals with a name board and loads the luggage - the fare was agreed when you booked, with waiting handled as your quote sets out."),
            ]
            tr = "".join('<tr><td><a href="/%s">%s routes</a></td><td><b>from &#163;%d</b> per vehicle</td></tr>' % (f, t, v) for t, v, f in rows)
            body = ("""<p class="ey">Group travel</p><h2>MPV Chauffeur across Essex, Suffolk, Cambridgeshire &amp; Norfolk</h2>
<p>When six, seven or eight of you travel together, one chauffeur-driven MPV beats a convoy: the whole party and the luggage in one vehicle, one fixed fare agreed at booking, and a chauffeur who meets you in arrivals with a name board on airport journeys.</p>
<h2>Example from-fares on routes we publish</h2>
<p>These come from our own route pages &mdash; each is a per-vehicle from-fare, with the exact price for your party confirmed at booking:</p>
<div id="wfcmpv1230"><table style="width:100%;border-collapse:collapse;margin:10px 0 18px"><tbody>""" + tr + """</tbody></table>
<style>#wfcmpv1230 td{padding:9px 10px;border-bottom:1px solid #e3ddd2}#wfcmpv1230 tr:nth-child(odd) td{background:#faf7f1}</style></div>
<p style='margin:16px 0'><a class='btn' href='/booking/'>Get your group fare</a> <a class='btn' href='tel:+442036678510' style='margin-left:8px'>Call 020 3667 8510</a></p>
<h2>Why groups choose a chauffeur</h2>
<p>Your chauffeur parks, walks into arrivals and waits with a name board while the group clears baggage &mdash; then loads every case to the vehicle. Flight delays are tracked automatically, the route is planned in advance, and drop-offs go to the door or straight to the terminal with charges handled as your written quote sets out.</p>
<h2>Journeys we run every week</h2>
<p>Airport meets at Stansted, Heathrow and Gatwick for arriving families. Cruise connections to <a href="/southampton-cruise-terminals.html">Southampton</a> and Harwich with cruise-sized luggage. University runs to Cambridge and Norwich. Business groups into London &mdash; see <a href="/fleet.html">the fleet</a> for vehicle sizes.</p>""")
            vis = "<h2>Questions about group chauffeur travel</h2>" + "".join(
                "<details><summary>%s</summary><p>%s</p></details>" % (q, a.replace(" - ", " &mdash; ")) for q, a in faqs)
            s = donor
            T2 = T + ""
            s = re.sub(r"<title>.*?</title>", "<title>%s</title>" % T2, s, count=1, flags=re.S)
            s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + D + m.group(2), s, count=1)
            s = re.sub(r'(<meta content=")[^"]*(" name="description")', lambda m: m.group(1) + D + m.group(2), s, count=1)
            s = s.replace("how-much-is-a-taxi-to-gatwick.html", slug)
            for pr in ("og:title", "twitter:title"):
                s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + T.replace("&amp;", "&") + m.group(2), s)
            for pr in ("og:description", "twitter:description"):
                s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % pr, lambda m: m.group(1) + D + m.group(2), s)
            s = re.sub(r"<h1>.*?</h1>", "<h1>MPV Chauffeur for Essex, Suffolk, Cambridgeshire &amp; Norfolk</h1>", s, count=1, flags=re.S)
            i = s.find('<section class="sc"><div class="w">'); j = s.find("</section>", i)
            if i < 0 or j < 0: return {"site": "wfc", "skip": "no-sc"}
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
                except Exception: pass
            hpos = s.find("</h1>"); spos = s.find('<section class="sc">')
            if 0 < hpos < spos:
                s = s[:hpos] + s[hpos:spos].replace("Gatwick", "Essex &amp; East Anglia") + s[spos:]
            s = s.replace("How Much Is A Taxi to Gatwick", "MPV Chauffeur Essex & East Anglia")
            if APPLY:
                io.open(outp, "w", encoding="utf-8", errors="surrogateescape").write(s)
            add_sitemap(ROOT, BASE, "/" + slug)
            res.update({"page": slug, "rows": len(rows), "bytes": len(s), "applied": APPLY})
        else:
            res["skip"] = "only-%d-town-fares" % len(rows)
    else:
        res["skip"] = "exists"
    # best-london: chauffeur-vs-taxi airport section (meet & greet / name board keyword cluster)
    bl = os.path.join(ROOT, "best-london-airport-transfer-service.html")
    b = rd(bl)
    if "wfcavt1230" not in b:
        sec = ("""<section id="wfcavt1230" style="margin:26px 0"><h2>At the airport: chauffeur vs taxi, step by step</h2>
<h3 style="font-size:1.05rem">Arrivals (meet and greet)</h3>
<p><strong>Chauffeur:</strong> parks in the short-stay, walks into the arrivals hall and waits with a name board. The flight is tracked live, waiting is handled as your quote sets out, and the luggage is loaded for you.</p>
<p><strong>Taxi or app car:</strong> with a black cab you queue at the rank outside the terminal; with a standard minicab or app car you typically walk out to a designated pickup zone or car park to find the driver, and waiting after a delayed flight often ticks up charges past a short grace period.</p>
<h3 style="font-size:1.05rem">Departures (drop-off)</h3>
<p><strong>Chauffeur:</strong> arrives ahead of time at your door, loads the bags and sets you down at the terminal, with airport drop-off charges handled as your written quote states &mdash; agreed before you travel.</p>
<p><strong>Taxi:</strong> drops at the terminal zone, with the airport drop-off fee typically added on top of the metered fare at the end of the ride.</p>
<p>Full comparison in the table above; group of five to eight? See our <a href="/mpv-chauffeur-essex-east-anglia.html">MPV chauffeur service for Essex &amp; East Anglia</a>.</p></section>""")
        if "wfcbl1230" in b and "</aside>" in b:
            b = b.replace("</aside>", "</aside>" + sec, 1)
            bak(bl); wv(bl, b)
            res["best_london_section"] = True
    return res

# ---------------- Rushxo ----------------
def rushxo():
    ROOT = "/var/www/rushxo.co.uk"; BASE = "https://rushxo.co.uk"
    slug = "mpv-8-seater-london-to-uk-cities.html"
    outp = os.path.join(ROOT, slug)
    if os.path.exists(outp): return {"site": "rushxo", "skip": "exists"}
    rows = []
    for city, cands in [("Birmingham", ["birmingham-london.html", "birmingham-taxi.html"]),
                        ("Bristol", ["bristol-to-heathrow-taxi.html", "bristol-airport-taxi.html"]),
                        ("Leicester", ["leicester-to-heathrow-taxi.html", "leicester-to-luton-taxi.html"]),
                        ("Nottingham", ["nottingham-to-heathrow-taxi.html", "nottingham-to-luton-taxi.html", "nottingham-taxi.html"]),
                        ("Cardiff", ["cardiff-to-heathrow-taxi.html"])]:
        for c in cands:
            p = os.path.join(ROOT, c)
            if os.path.exists(p):
                v = scan_min_fare(p)
                if v: rows.append((city, v, c)); break
    if len(rows) < 3: return {"site": "rushxo", "skip": "only-%d" % len(rows)}
    donor_path = None
    for c in ["london-sw7-lhr-8-seater-luggage.html", "birmingham-london.html"]:
        p = os.path.join(ROOT, c)
        if os.path.exists(p) and len(rd(p)) > 20000: donor_path = p; break
    if not donor_path: return {"site": "rushxo", "skip": "no-donor"}
    donor = rd(donor_path)
    h1 = donor.find("<h1"); foot = donor.find("<footer")
    if foot < 0: foot = donor.find("</body>")
    if h1 < 0 or foot < 0: return {"site": "rushxo", "skip": "donor-markers"}
    T = "MPV &amp; 8-Seater Taxi: London to Birmingham, Bristol, Leicester, Nottingham &amp; Cardiff | Rushxo"
    D = ("Long-distance group travel in one vehicle: MPV and 8-seater taxis between London and the UK's "
         "big cities at one fixed per-vehicle fare, with flight tracking on airport legs.")
    faqs = [
     ("Is an 8-seater cheaper than the train for a group?", "Often, door to door: one fixed fare covers the whole vehicle, so eight sharing split one price rather than buying eight walk-up tickets - and the luggage travels with you."),
     ("How many passengers can travel?", "Up to eight passengers per vehicle with luggage space to match. For more people we run multiple vehicles on the same booking."),
     ("Do you run these routes overnight?", "Long-distance runs are pre-booked around your schedule - tell us the date and time and we plan the driver and route in advance."),
    ]
    m = re.search(r'tel:(\+?[0-9]+)', donor)
    telbtn = ('<a href="tel:%s" style="display:inline-block;margin-left:8px;padding:12px 22px;border:2px solid #0b5fff;border-radius:10px;font-weight:700;color:#0b5fff;text-decoration:none">Call us</a>' % m.group(1)) if m else ""
    book = "/getlondontransfer-booking/" if os.path.isdir(os.path.join(ROOT, "getlondontransfer-booking")) else "/contact.html"
    tr = "".join('<tr><td><a href="/%s">%s</a></td><td><b>from &#163;%d</b> per car</td></tr>' % (f, "London &#8596; " + c, v) for c, v, f in rows)
    body = ("""<div style="max-width:980px;margin:0 auto;padding:28px 18px 44px">
<h1>MPV &amp; 8-Seater: London to Birmingham, Bristol, Leicester, Nottingham &amp; Cardiff</h1>
<p>Intercity group travel without the platform changes: one MPV or 8-seater takes up to eight of you and the luggage door to door, at one fixed fare for the whole vehicle &mdash; mpv taxi runs, 8 seater airport taxi legs and group airport transfers included.</p>
<section><h2>From-fares on routes we publish</h2>
<p>Figures below come from our own route pages (per-car from-fares); your exact group price is confirmed when you book:</p>
<div id="rxmpv2"><table style="width:100%;border-collapse:collapse;margin:10px 0 16px"><tbody>""" + tr + """</tbody></table>
<style>#rxmpv2 td{padding:9px 10px;border-bottom:1px solid #d9e4f7}#rxmpv2 tr:nth-child(odd) td{background:#f2f7ff}
@media(max-width:600px){h1{font-size:1.35rem}}</style></div>
<p><a href=\"""" + book + """\" style="display:inline-block;background:#0b5fff;color:#fff;padding:12px 26px;border-radius:10px;font-weight:800;text-decoration:none">Get a group quote</a>""" + telbtn + """</p></section>
<section><h2>Why groups go by road between cities</h2>
<p>Eight walk-up rail tickets on a Friday rarely beat one fixed vehicle fare &mdash; and the vehicle leaves when you do, from your door, with the kit in the back. Airport legs include flight tracking, and child seats come on request.</p></section>
<section><h2>Your questions answered</h2>""" + "".join("<h3>%s</h3><p>%s</p>" % (q, a.replace(" - ", " &mdash; ")) for q, a in faqs) + """</section>
<section><h2>Related</h2><p>""" + " &middot; ".join('<a href="/%s">%s</a>' % (f, c) for c, v, f in rows) + """</p></section>
</div>""")
    ld = faq_ld(BASE, slug, "MPV & 8-Seater London to UK Cities", faqs)
    head = head_swap(donor[:h1], T, D, os.path.basename(donor_path), slug, ld)
    page = head + body + "\n" + donor[foot:]
    if APPLY:
        io.open(outp, "w", encoding="utf-8", errors="surrogateescape").write(page)
    add_sitemap(ROOT, BASE, "/" + slug)
    # hub link from homepage strip added earlier (rxmpv1230)
    idx = os.path.join(ROOT, "index.html")
    t = rd(idx)
    if slug not in t and "rxmpv1230" in t:
        bak(idx)
        wv(idx, t.replace("Get a group quote</a>", 'Get a group quote</a> <a href="/%s" style="display:inline-block;margin-left:10px;padding:12px 22px;border:2px solid #0b5fff;border-radius:10px;font-weight:700;color:#0b5fff;text-decoration:none">City-to-city fares</a>' % slug, 1))
    return {"site": "rushxo", "page": slug, "rows": len(rows), "bytes": len(page), "applied": APPLY}

def main():
    for fn in (banbury, hlt, gat, wfc, rushxo):
        try: OUT.append(fn())
        except Exception as e: OUT.append({"site": fn.__name__, "error": str(e)})
        print(OUT[-1], flush=True)
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in OUT: lg.write(json.dumps(o) + "\n")

if __name__ == "__main__":
    main()
