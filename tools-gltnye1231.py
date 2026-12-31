#!/usr/bin/env python3
# gltnye1231: publish GLT blog article "free NYE fireworks views near Cannon Street",
# link it from /cities/cannon-street-station/ and the blog index if present, add to sitemap.
import os, re, datetime

R = "/docker/getlondontransfer/html"
SLUG = "blog/cannon-street-fireworks-free-view.html"
URL = "https://getlondontransfer.co.uk/" + SLUG
TITLE = "Free NYE Fireworks Views Near Cannon Street | London Guide"
DESC = ("Where to watch the London New Year fireworks free near Cannon Street and Millennium Bridge, "
        "what happens when the last trains leave, and how to get home with a pre-booked fixed-fare taxi.")

BODY = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
<link rel="canonical" href="__URL__"/>
<meta property="og:title" content="__TITLE__"><meta property="og:description" content="__DESC__"><meta property="og:type" content="article"><meta property="og:url" content="__URL__">
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://getlondontransfer.co.uk/"},{"@type":"ListItem","position":2,"name":"Free NYE fireworks views near Cannon Street","item":"__URL__"}]},{"@type":"Article","headline":"Free New Year fireworks views near Cannon Street","datePublished":"2026-12-31","dateModified":"2026-12-31","mainEntityOfPage":"__URL__","author":{"@type":"Organization","name":"Get London Transfer"},"publisher":{"@type":"Organization","name":"Get London Transfer"}}]}</script>
<style>*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,-apple-system,sans-serif;color:#1a1d23;line-height:1.75;background:#fff}
.hd{background:#0d1117;padding:14px 24px;display:flex;align-items:center;gap:18px;position:sticky;top:0;z-index:9}
.hd a{color:#fff;text-decoration:none;font-weight:700}.hd .bk{margin-left:auto;background:#e8b740;color:#111;padding:9px 22px;border-radius:9px;font-size:15px}
.wrap{max-width:760px;margin:0 auto;padding:40px 20px 60px}h1{font-size:clamp(26px,4.5vw,38px);line-height:1.2;margin:10px 0 14px}
h2{font-size:clamp(20px,3vw,27px);margin:36px 0 12px}p{margin:0 0 16px}ul{margin:0 0 16px 22px}li{margin-bottom:8px}
.crumb{font-size:14px;color:#6b7280}.crumb a{color:#6b7280}
.note{background:#fdf6e3;border-left:4px solid #e8b740;padding:14px 16px;border-radius:0 10px 10px 0;margin:0 0 18px}
.cta{background:#0d1117;color:#fff;border-radius:14px;padding:26px 22px;text-align:center;margin:34px 0}
.cta a.b{display:inline-block;background:#e8b740;color:#111;font-weight:700;padding:13px 30px;border-radius:10px;text-decoration:none;margin:12px 8px 0}
.cta a.t{display:inline-block;border:2px solid #fff;color:#fff;font-weight:700;padding:11px 26px;border-radius:10px;text-decoration:none;margin:12px 8px 0}
footer{background:#0d1117;color:#8a8f98;text-align:center;padding:34px 20px;font-size:14px}footer a{color:#8a8f98}</style></head>
<body><div class="hd"><a href="/">Get London Transfer</a><a class="bk" href="/#book">Book now</a></div>
<div class="wrap">
<p class="crumb"><a href="/">Home</a> &rsaquo; <a href="/cities/cannon-street-station/">Cannon Street station</a> &rsaquo; Free fireworks views</p>
<h1>Watching the London New Year fireworks for free near Cannon Street</h1>
<p>The official midnight fireworks on the Thames are a ticketed event, and the riverside viewing areas around the London Eye sell out well in advance. But every year thousands of people see in the New Year without a ticket, and the stretch of riverbank around <a href="/cities/cannon-street-station/">Cannon Street station</a> and the Millennium Bridge is one of the best-known places to do it.</p>
<h2>Why Cannon Street?</h2>
<ul>
<li><strong>Just outside the ticketed zone.</strong> The paid viewing areas stop before this part of the north bank, so you can stand here without a ticket.</li>
<li><strong>A sight line down the river.</strong> You are looking west along the Thames towards the display. Be honest with your expectations: the view is partial and buildings block some of the lower bursts, but the midnight sky show is clearly visible.</li>
<li><strong>Room to disperse.</strong> Unlike the pinch points at Westminster and Embankment, the City streets behind Cannon Street give crowds somewhere to go after midnight.</li>
</ul>
<div class="note"><strong>Arrive early and travel light.</strong> The riverside fills up from mid-evening on 31 December. Police may close streets or move crowds on when areas are full, so have a back-up spot in mind (St Paul's side streets or further east along the river).</div>
<h2>The journey home is the real problem</h2>
<p>Getting there is easy. Getting home is where every New Year's Eve plan falls apart.</p>
<p>Southeastern has in past years advertised extra late services from Cannon Street into the early hours of New Year's Day &mdash; roughly until 2:30am &mdash; and then the station typically shuts over the New Year break, often with no service from 1 to 3 January. Always check live times before you rely on a train: engineering work over the holiday period changes year to year.</p>
<p>That combination catches people out every year: the last extra trains leave while the crowds are still celebrating, and anyone left after that discovers the boards are blank and the shutters are down. At that point everyone reaches for a taxi at once, and on-demand apps respond the way they always do at 2am on 1 January &mdash; with surge pricing and long waits.</p>
<h2>How to not get stranded</h2>
<ul>
<li><strong>Pre-book your ride home.</strong> A pre-booked private hire car has a fixed fare agreed when you book &mdash; no surge, no meter, no 2am auction. Book it days ahead for a pickup time after midnight.</li>
<li><strong>Pick a sensible pickup point.</strong> Streets immediately around the river may be closed after midnight. A pickup a few minutes' walk north or east of Cannon Street is usually faster than fighting for the kerb outside the station.</li>
<li><strong>Travelling on on New Year's Day?</strong> With the station shut, a pre-booked car is the reliable way to make an early flight. We cover all London airports with flight tracking and meet &amp; greet on return legs.</li>
</ul>
<div class="cta"><h2 style="margin:0 0 6px">Book your New Year ride home now</h2>
<p style="color:#c6cbd4;margin:0 0 4px">Fixed fare agreed at booking &middot; TfL-licensed (11588) &middot; 24/7 &middot; free cancellation up to 24h before</p>
<a class="b" href="/#book">Get a fixed price</a><a class="t" href="tel:+442088889988">020 8888 9988</a></div>
<h2>Useful pages</h2>
<ul>
<li><a href="/cities/cannon-street-station/">Cannon Street station transfers</a></li>
<li><a href="/airport-transfers.html">London airport transfers</a></li>
<li><a href="/booking.html">How booking works</a></li>
</ul>
</div>
<footer><p>Get London Transfer &middot; TfL licence 11588 &middot; <a href="/">getlondontransfer.co.uk</a></p></footer>
</body></html>"""

html = BODY.replace("__TITLE__", TITLE).replace("__DESC__", DESC).replace("__URL__", URL)
os.makedirs(R + "/blog", exist_ok=True)
open(R + "/" + SLUG, "w", encoding="utf-8").write(html)
print("article written:", SLUG, len(html), "bytes")

# link from the cities hub page (so it is not an orphan)
hub = R + "/cities/cannon-street-station/index.html"
if os.path.isfile(hub):
    s = open(hub, encoding="utf-8", errors="surrogateescape").read()
    if "cannon-street-fireworks-free-view" not in s:
        blk = ('<section id="gltnye1231" style="max-width:900px;margin:30px auto;padding:0 20px">'
               '<p><strong>New Year\'s Eve:</strong> <a href="/blog/cannon-street-fireworks-free-view.html">'
               'Where to watch the midnight fireworks free near Cannon Street &mdash; and how to get home after the last train</a>.</p></section>')
        i = s.rfind("</main>")
        if i == -1: i = s.rfind("</body>")
        open(hub, "w", encoding="utf-8", errors="surrogateescape").write(s[:i] + blk + s[i:])
        print("linked from cities hub")
else:
    print("WARN cities hub not found")

# sitemap
sm = R + "/sitemap.xml"
t = open(sm, encoding="utf-8", errors="surrogateescape").read()
if URL not in t:
    ent = "<url><loc>%s</loc><lastmod>2026-12-31</lastmod></url>" % URL
    t = t.replace("</urlset>", ent + "</urlset>")
    open(sm, "w", encoding="utf-8", errors="surrogateescape").write(t)
    print("sitemap: added")
# pending check from before: are the two cannibal hubs still in the sitemap?
print("cannibals-in-sitemap:", len(re.findall(r"london-airport-transfers\.html|airport-transfers-hub\.html", t)))
print("DONE")
