#!/usr/bin/env python3
# wfcnew1230: create how-much-is-a-taxi-to-stansted.html and -london-city.html on WFC,
# cloned from the gatwick page shell, with real fares reused from WFC's own route pages.
# A page is only built if at least 3 real route fares exist for that airport. Sitemap updated.
import io, os, re, json, sys, glob

ROOT = "/var/www/woodfordchauffeurcars.co.uk"
APPLY = "--apply" in sys.argv
LOG = "/root/px/wfcnew1230.jsonl"
TEL = "+442036678510"; TELTXT = "020 3667 8510"
DONOR = os.path.join(ROOT, "how-much-is-a-taxi-to-gatwick.html")
BASE = "https://www.woodfordchauffeurcars.co.uk"

PREF = ["central-london","city-of-london","london","westminster","canary-wharf","kensington",
 "camden","islington","hackney","stratford","woodford","south-woodford","walthamstow","ilford",
 "romford","enfield","barnet","kingston","croydon","bromley","loughton","chigwell","brentwood",
 "chelmsford","basildon","watford","st-albans","guildford","sevenoaks","maidstone","southend"]

def rd(p): return io.open(p, encoding="utf-8", errors="surrogateescape").read()
def disp(slug): return slug.replace("-", " ").title().replace("Of", "of")

def scan(pat):
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "*%s*.html" % pat))):
        b = os.path.basename(f)
        if ".bak" in b or b.startswith("how-much"): continue
        i = b.find(pat)
        if i <= 0: continue
        m = re.findall(r"from \u00a3([0-9]+)", rd(f))
        if m: out[b[:i]] = (min(int(x) for x in m), b)
    return out

def pick(d, n=6):
    rows = [(o,) + d[o] for o in PREF if o in d]
    if len(rows) < n:
        rest = sorted(((o,) + v for o, v in d.items() if o not in PREF), key=lambda r: r[1])
        rows += rest[: n - len(rows)]
    return rows[:n]

def faq_ld(qs):
    return json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]},
        ensure_ascii=False)

def body(name, rows, extra):
    tr = "".join('<tr><td><a href="/%s">%s to %s</a></td><td><strong>from &#163;%d</strong> per car</td></tr>'
                 % (f, disp(o), name, fare) for (o, fare, f) in rows)
    more = " &middot; ".join('<a href="/%s">%s</a>' % (f, disp(o)) for (o, fare, f) in rows)
    return ("""<p class="ey">Your guide</p><h2>How Much Is a Taxi to {N}? Fixed Fares Explained (2026)</h2>
<p>{INTRO}</p>
<h2>What you need to know</h2>
<p>Every journey is one fixed fare for the whole car, agreed when you book &mdash; there is no meter, so traffic on the day does not change the price. The fare covers the vehicle, your chauffeur, meet and greet and flight monitoring.</p>
<div id='wfchm1230'><h2>Example fixed fares to {N}</h2>
<p>These are live from-fares published on our route pages:</p>
<table style='width:100%;border-collapse:collapse;margin:10px 0 18px'><tbody>{TR}</tbody></table>
<p><em>Travelling as a group?</em> Our <a href='/fleet.html'>MPVs and larger vehicles</a> carry five to eight passengers with luggage at one fixed per-car fare &mdash; one vehicle into London for the whole party, often less per person than separate cars or rail tickets.</p>
<p style='margin:16px 0'><a class='btn' href='/booking/'>Get your exact fixed fare</a> <a class='btn' href='tel:{TEL}' style='margin-left:8px'>Call {TELTXT}</a></p>
<style>#wfchm1230 td{{padding:9px 10px;border-bottom:1px solid #e3ddd2}}#wfchm1230 tr:nth-child(odd) td{{background:#faf7f1}}</style></div>
<h2>Our service</h2>
<p>Your chauffeur meets you with a name board, helps with luggage and takes the route planned for the day. We track the inbound flight on airport pickups, accept card payment and can provide a VAT receipt. Child seats are available on request.</p>
<h2>How to book</h2>
<p>Book online in a couple of minutes at <a href="/booking/">our booking page</a>, or call <a href="tel:{TEL}">{TELTXT}</a>. You see the fixed fare before you confirm.</p>
<h2>If your flight is delayed or early</h2>
<p>{DELAY}</p>
<h2>More routes</h2>
<p>{MORE}</p>""").format(N=name, INTRO=extra["intro"], TR=tr, TEL=TEL, TELTXT=TELTXT,
                          DELAY=extra["delay"], MORE=more)

PAGES = {
 "stansted": {
  "slug": "how-much-is-a-taxi-to-stansted.html",
  "name": "Stansted",
  "pat": "-to-stansted",
  "title": "How Much Is a Taxi to Stansted? Fixed Fares Explained (2026) | Woodford",
  "desc": "How much a taxi to Stansted costs from London and the Home Counties. Fixed per-car fares with meet and greet, flight tracking and card payment.",
  "h1": "How Much Is a Taxi to Stansted? Fixed Fares Explained (2026)",
  "intro": "Stansted sits at the top of the M11, which makes it a quick run from east and north London and from Essex and Hertfordshire. The cost of a taxi depends on where you start, the vehicle you need and when you travel &mdash; and with a fixed fare, you know the number before you set off.",
  "delay": "We monitor the inbound flight and adjust the pickup to the actual landing time on Stansted collections, and for departures your chauffeur plans around live M11 traffic so you arrive with time in hand.",
  "faqs": [
   ("Is the fare to Stansted fixed?", "Yes. The fare is agreed when you book, one price for the whole car, and it does not change on the day."),
   ("How far ahead should I book a Stansted taxi?", "As soon as your plans are firm. Early-morning departures are the busiest slots, so a day or more of notice helps, though we take later bookings when a car is available."),
   ("Do you track flights into Stansted?", "Yes. On airport pickups the chauffeur follows the actual landing time and meets you in arrivals with a name board."),
   ("Can a group with luggage travel together?", "Yes. Tell us the headcount and bags when booking and we size the vehicle to the party - our MPVs and larger vehicles take five to eight passengers with luggage at one fixed per-car fare."),
  ]},
 "london-city": {
  "slug": "how-much-is-a-taxi-to-london-city.html",
  "name": "London City Airport",
  "pat": "-to-london-city",
  "title": "How Much Is a Taxi to London City Airport? Fixed Fares (2026) | Woodford",
  "desc": "How much a taxi to London City Airport costs from across London and the Home Counties. Fixed per-car fares with meet and greet and flight tracking.",
  "h1": "How Much Is a Taxi to London City Airport? Fixed Fares Explained (2026)",
  "intro": "London City is the closest airport to central and east London, tucked beside Royal Docks. Short runs from the City, Canary Wharf and east London are its bread and butter, and a fixed per-car fare means the price is settled before you leave the office or home.",
  "delay": "We monitor the inbound flight and adjust the pickup to the actual landing time on London City collections; for departures the chauffeur plans around the day's traffic so the short run stays short.",
  "faqs": [
   ("Is the fare to London City Airport fixed?", "Yes. The fare is agreed when you book, one price for the whole car, and it does not change on the day."),
   ("How early should I leave for London City Airport?", "City is the quickest London airport to move through, but roads around the Docks vary by hour. Book the pickup around your check-in time and the chauffeur plans the route on the day."),
   ("Do you track flights into London City?", "Yes. On airport pickups the chauffeur follows the actual landing time and meets you in arrivals with a name board."),
   ("Can a group with luggage travel together?", "Yes. Our MPVs and larger vehicles take five to eight passengers with luggage at one fixed per-car fare - one vehicle for the whole party."),
  ]},
}

def build(key):
    cfg = PAGES[key]
    out_p = os.path.join(ROOT, cfg["slug"])
    if os.path.exists(out_p): return {"f": cfg["slug"], "skip": "exists"}
    rows = pick(scan(cfg["pat"]))
    if len(rows) < 3: return {"f": cfg["slug"], "skip": "only-%d-fares" % len(rows)}
    s = rd(DONOR)
    # head swaps
    s = re.sub(r"<title>.*?</title>", "<title>%s</title>" % cfg["title"], s, count=1, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + cfg["desc"] + m.group(2), s, count=1)
    for prop in ("og:title", "twitter:title"):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % prop, lambda m: m.group(1) + cfg["title"] + m.group(2), s)
    for prop in ("og:description", "twitter:description"):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % prop, lambda m: m.group(1) + cfg["desc"] + m.group(2), s)
    s = s.replace("how-much-is-a-taxi-to-gatwick.html", cfg["slug"])
    # h1 + hero
    s = re.sub(r"<h1>.*?</h1>", "<h1>%s</h1>" % cfg["h1"], s, count=1, flags=re.S)
    # replace sc section inner
    i = s.find('<section class="sc"><div class="w">')
    if i < 0: return {"f": cfg["slug"], "skip": "no-sc"}
    j = s.find("</section>", i)
    inner_old = s[i:j]
    if "<section" in inner_old[10:]: return {"f": cfg["slug"], "skip": "nested-section"}
    s = s[:i] + '<section class="sc"><div class="w">' + body(cfg["name"], rows, cfg) + "</div>" + s[j:]
    # FAQ LD swap (raw_decode to find the exact FAQPage object boundaries)
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        c = m.group(1)
        if '"FAQPage"' not in c: continue
        try:
            st = c.find("{")
            ld, end = json.JSONDecoder().raw_decode(c[st:])
            if ld.get("@type") == "FAQPage":
                s = s.replace(c[st:st+end], faq_ld(cfg["faqs"]), 1)
                break
        except Exception:
            pass
    # visible FAQ: append details block before closing of sc? donor FAQ lived inside sc (replaced). Add ours.
    vis = "<h2>Questions about this journey</h2>" + "".join(
        "<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in cfg["faqs"])
    s = s.replace("<h2>More routes</h2>", vis + "<h2>More routes</h2>", 1)
    # residual Gatwick words in hero/lede between h1 and sc start
    hpos = s.find("</h1>"); spos = s.find('<section class="sc">')
    if 0 < hpos < spos:
        seg = s[hpos:spos].replace("Gatwick", cfg["name"])
        s = s[:hpos] + seg + s[spos:]
    if APPLY:
        io.open(out_p, "w", encoding="utf-8", errors="surrogateescape").write(s)
        sm = os.path.join(ROOT, "sitemap.xml")
        t = rd(sm)
        if cfg["slug"] not in t:
            ent = "<url><loc>%s/%s</loc></url>" % (BASE, cfg["slug"])
            t = t.replace("</urlset>", ent + "\n</urlset>")
            io.open(sm, "w", encoding="utf-8").write(t)
    return {"f": cfg["slug"], "rows": len(rows), "bytes": len(s), "applied": APPLY}

def main():
    out = [build(k) for k in PAGES]
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")
    print(json.dumps(out, indent=0))

if __name__ == "__main__":
    main()
