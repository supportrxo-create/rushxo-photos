#!/usr/bin/env python3
"""Banbury: build the missing reverse route pages (X -> Banbury).

The site has 74 banbury-to-X route pages and only 5 reverses, so every inbound
query ("heathrow to banbury taxi") has no page. Each new page is built from its
existing twin and reuses that twin's OWN published fare, distance and duration.
Nothing is invented: if a twin's fare or distance can't be parsed, the page is
skipped rather than guessed.

Content is written from the arrival angle -- being collected at the origin and
brought into Banbury -- so it does not duplicate the departure-angle twin.
"""
import os, re, sys, json, html as H

ROOT = '/docker/banburytaxis/site'
SITE = 'https://banburytaxis.com'
LOG = '/root/px/banrev1229.json'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

if UNDO:
    if not os.path.exists(LOG):
        print('no log'); sys.exit(1)
    removed = 0
    for d in json.load(open(LOG)):
        f = os.path.join(d, 'index.html')
        if os.path.exists(f):
            os.remove(f)
        if os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d); removed += 1
    print('removed %d generated pages' % removed); sys.exit(0)

def read(p):
    return open(p, encoding='utf-8', errors='replace').read()

def plain(h):
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', H.unescape(t))

AIRPORTS = ('airport', 'heathrow', 'gatwick', 'stansted', 'luton', 'birmingham-airport',
            'bristol-airport', 'east-midlands', 'london-city')
STATIONS = ('station', 'parkway', 'euston', 'paddington', 'marylebone')

def pretty(slug):
    """banbury-to-bicester-village-taxi -> Bicester Village"""
    s = slug[len('banbury-to-'):]
    s = re.sub(r'-taxi$', '', s)
    words = s.split('-')
    small = {'on', 'the', 'in', 'upon', 'under', 'of', 'and'}
    out = []
    for i, w in enumerate(words):
        out.append(w if (w in small and i) else w.capitalize())
    name = ' '.join(out)
    name = name.replace('Bicester North Station', 'Bicester North station')
    return name

forward = sorted(d for d in os.listdir(ROOT)
                 if d.startswith('banbury-to-') and os.path.isdir(os.path.join(ROOT, d))
                 and os.path.exists(os.path.join(ROOT, d, 'index.html')))

made, skipped, dirs = [], [], []
for slug in forward:
    dest = pretty(slug)
    base = re.sub(r'^banbury-to-', '', re.sub(r'-taxi$', '', slug))
    rev_slug = '%s-to-banbury-taxi' % base
    rev_dir = os.path.join(ROOT, rev_slug)
    if os.path.exists(rev_dir):
        continue

    h = read(os.path.join(ROOT, slug, 'index.html'))
    txt = plain(h)

    fare = re.search(r'£\s?([0-9]{2,4})', txt)
    miles = re.search(r'([0-9]+(?:\.[0-9]+)?)\s*miles', txt)
    mins = re.search(r'\b([0-9]{2,3})\s*(?:minutes|mins)\b', txt)
    if not (fare and miles):
        skipped.append((rev_slug, 'no fare or distance in twin'))
        continue
    fare_v, miles_v = fare.group(1), miles.group(1)
    mins_v = mins.group(1) if mins else None

    is_air = any(k in base for k in AIRPORTS)
    is_stn = any(k in base for k in STATIONS)

    # shell from the twin, so nav/footer/styling match exactly
    i, j = h.find('<main'), h.find('</main>')
    if i < 0 or j < 0:
        skipped.append((rev_slug, 'no main element')); continue
    head, tail = h[:i], h[j + len('</main>'):]

    title = '%s to Banbury Taxi | Fixed Fare from £%s' % (dest, fare_v)
    desc = ('Pre-booked taxi from %s to Banbury at a fixed fare agreed when you book, '
            'about %s miles by road%s. Door to door into Banbury and the OX16 villages.'
            % (dest, miles_v, (', around %s minutes' % mins_v) if mins_v else ''))
    canon = '%s/%s/' % (SITE, rev_slug)

    # pickup paragraph depends on what the origin actually is
    if is_air:
        pickup = ('<h2>Being collected at %s</h2>'
                  '<p>Send us your flight number when you book and your driver tracks the '
                  'arrival. If the flight lands early or late, the pickup moves with it. '
                  'For meet and greet your driver waits in arrivals with a name board and '
                  'helps with the bags out to the car. If you would rather be picked up at '
                  'the kerb once you are through, tell us and we will arrange that instead.</p>'
                  '<p>Everything is pre-booked private hire, so the car is confirmed before '
                  'you fly rather than found on arrival.</p>' % dest)
    elif is_stn:
        pickup = ('<h2>Being collected at %s</h2>'
                  '<p>Give us your train and we will have the car there for it. Your driver '
                  'waits at the pickup point and helps with luggage. If the train runs late, '
                  'the pickup moves with it at no extra charge, because the fare is agreed '
                  'when you book rather than run on a meter.</p>' % dest)
    else:
        pickup = ('<h2>Being collected in %s</h2>'
                  '<p>We collect from any address in %s: a house, a hotel, an office or a '
                  'venue. Give us the postcode when you book and the car comes to the door at '
                  'the time you set. The fare is agreed up front, so traffic on the day does '
                  'not change what you pay.</p>' % (dest, dest))

    timing = ('<p>The run covers about %s miles%s, though the time of day matters more than '
              'the distance on this route.</p>'
              % (miles_v, (' and usually takes around %s minutes' % mins_v) if mins_v else ''))

    main = """<main id="main">
<section class="hero hero--inner"><div class="wrap hero__grid"><div class="hero__copy">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li><a href="/routes/">Routes</a></li><li><span aria-current="page">%(dest)s to Banbury</span></li></ol></nav>
<h1>%(dest)s to Banbury Taxi</h1>
<p class="lede">A pre-booked car from %(dest)s into Banbury, at a fixed fare agreed when you book. About %(miles)s miles by road. From £%(fare)s.</p>
<p><a class="btn" href="/contact/">Get a fixed price</a></p>
</div></div></section>

<section class="wrap">
<h2>The inbound run into Banbury</h2>
<p>This is the return leg of our <a href="/%(fwd)s/">Banbury to %(dest)s</a> route, priced the same way: one fixed fare, agreed before you travel. %(timing_inner)s</p>
%(pickup)s

<h2>Arriving into Banbury</h2>
<p>We drop anywhere in Banbury and the surrounding OX16 area: the town centre, Banbury station, the Horton General Hospital, the business parks off the M40, or any of the villages around the town. Tell us the postcode when you book and the driver takes you to the door rather than to a rank or a drop-off point.</p>
<p>If you are arriving late, that is not a problem: the booking is held for the time you give us and the driver will be there for it.</p>

<h2>Which vehicle</h2>
<p>A saloon suits one or two people with normal luggage. An estate or MPV is the sensible choice for three or four with cases, and we have larger vehicles for groups. Tell us how many are travelling and how many bags when you book, and we will put the right car on it rather than guessing on the day.</p>
<p>Pets are welcome; just let us know in advance so the right car comes.</p>

<h2>What the fixed fare means</h2>
<p>The price is agreed when you book and does not change afterwards. There is no meter running in traffic and no surge pricing at busy times. What we quote is what you pay.</p>

<h2>Questions about the %(dest)s run</h2>
<details><summary>Is the fare the same in both directions?</summary><p>It is priced the same way. The quote for %(dest)s to Banbury is confirmed when you book, exactly as it is on the outbound leg.</p></details>
<details><summary>What if I am delayed?</summary><p>Tell us the flight or train and we track it. If you are late, the pickup moves with you.</p></details>
<details><summary>Can I book a return?</summary><p>Yes. Book both legs together and we will confirm each one with its own fixed price.</p></details>
<details><summary>How far in advance should I book?</summary><p>The earlier the better for early mornings and busy periods, but we take short-notice bookings whenever we have a car free.</p></details>

<h2>Related pages</h2>
<ul>
<li><a href="/%(fwd)s/">Banbury to %(dest)s taxi</a></li>
<li><a href="/routes/">All Banbury routes</a></li>
<li><a href="/airports/">Banbury airport transfers</a></li>
<li><a href="/contact/">Contact us</a></li>
</ul>

<p><a class="btn" href="/contact/">Ask what %(dest)s to Banbury costs</a></p>
</section>
</main>""" % dict(dest=H.escape(dest), miles=miles_v, fare=fare_v, fwd=slug,
                  pickup=pickup, timing_inner=timing.replace('<p>', '').replace('</p>', ''))

    ld = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": "%s to Banbury taxi" % dest,
        "serviceType": "Private hire taxi transfer",
        "areaServed": {"@type": "Place", "name": "Banbury, Oxfordshire"},
        "provider": {"@type": "LocalBusiness", "name": "Banbury Taxis", "url": SITE},
        "url": canon,
    }
    crumbs = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Routes", "item": SITE + "/routes/"},
            {"@type": "ListItem", "position": 3, "name": "%s to Banbury" % dest, "item": canon},
        ],
    }

    # rebuild the head cleanly rather than inheriting the twin's tags
    nh = head
    nh = re.sub(r'<title>.*?</title>', '<title>%s</title>' % H.escape(title), nh, count=1, flags=re.S)
    nh = re.sub(r'<meta[^>]+name=["\']description["\'][^>]*>',
                '<meta name="description" content="%s">' % H.escape(desc, quote=True), nh, count=1)
    nh = re.sub(r'<link[^>]+rel=["\']canonical["\'][^>]*>',
                '<link rel="canonical" href="%s">' % canon, nh, count=1)
    nh = re.sub(r'(<meta[^>]+property=["\']og:title["\'][^>]+content=)["\'][^"\']*["\']',
                lambda m: m.group(1) + '"%s"' % H.escape(title, quote=True), nh, count=1)
    nh = re.sub(r'(<meta[^>]+property=["\']og:description["\'][^>]+content=)["\'][^"\']*["\']',
                lambda m: m.group(1) + '"%s"' % H.escape(desc, quote=True), nh, count=1)
    nh = re.sub(r'(<meta[^>]+property=["\']og:url["\'][^>]+content=)["\'][^"\']*["\']',
                lambda m: m.group(1) + '"%s"' % canon, nh, count=1)
    # drop the twin's JSON-LD, add our own
    nh = re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>', '', nh)
    nh = nh.replace('</head>',
                    '<script type="application/ld+json">%s</script>\n'
                    '<script type="application/ld+json">%s</script>\n</head>'
                    % (json.dumps(ld), json.dumps(crumbs)), 1)

    page = nh + main + tail
    made.append((rev_slug, dest, fare_v, miles_v))
    dirs.append(rev_dir)
    if APPLY:
        os.makedirs(rev_dir, exist_ok=True)
        open(os.path.join(rev_dir, 'index.html'), 'w', encoding='utf-8').write(page)

print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
print('  forward routes        : %d' % len(forward))
print('  reverse pages to build: %d' % len(made))
print('  skipped (no real data): %d' % len(skipped))
for s, why in skipped[:6]:
    print('      %-44s %s' % (s, why))
for s, d, f, m in made[:8]:
    print('      + %-44s £%s, %s mi' % (s, f, m))
if APPLY:
    json.dump(dirs, open(LOG, 'w'))
    print('  undo log: %s' % LOG)
