#!/usr/bin/env python3
"""TOTG task #5: build the missing reverse route pages under /routes/.

For each a-to-b route with no b-to-a page, builds the reverse from the forward
twin's own data: display names from its h1, miles/minutes/fare from its text
(fare omitted when the twin shows none). Copy is arrival-angle (airport or
station pickup, meet and greet, flight tracking) -- approved claims only --
with three phrasing variants rotated by slug hash so bodies differ.
Dedupe gate normalises slugs (drops -airport/-taxi) against the whole site so
no alias duplicates are created. Also links each new page from its twin and
appends sitemap entries. Undo log covers twin edits + sitemap; created pages
are listed in /root/px/totgrev1229-created.txt for removal if needed.
"""
import os, re, sys, json, html, hashlib

SITE = '/var/www/taxionthego.co.uk'
ROOT = SITE + '/routes'
LOG = '/root/px/totgrev1229.jsonl'
CREATED = '/root/px/totgrev1229-created.txt'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

if UNDO:
    import shutil
    n = 0
    if os.path.exists(CREATED):
        for line in open(CREATED, encoding='utf-8'):
            d = line.strip()
            if d and os.path.isdir(d):
                shutil.rmtree(d); n += 1
    m = 0
    for line in open(LOG, encoding='utf-8'):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if os.path.exists(r['p']):
            open(r['p'], 'w', encoding='utf-8').write(r['o']); m += 1
    print('removed %d created dirs, reverted %d edits' % (n, m)); sys.exit(0)

def norm(slug):
    s = slug.replace('-airport', '').replace('-taxi', '')
    return s

# site-wide slug inventory for the dedupe gate
site_slugs = set()
for dp, dn, fn in os.walk(SITE):
    dn[:] = [d for d in dn if d not in ('booking-logs', 'node_modules', '.git')]
    if 'index.html' in fn:
        site_slugs.add(os.path.basename(dp))
site_norm = {norm(s) for s in site_slugs}

route_slugs = set(d for d in os.listdir(ROOT)
                  if os.path.isfile(os.path.join(ROOT, d, 'index.html')))

AIRPORTY = ('gatwick', 'heathrow', 'luton', 'stansted', 'city-airport', 'southend')

def parse_twin(slug):
    h = open(os.path.join(ROOT, slug, 'index.html'), encoding='utf-8', errors='replace').read()
    m = re.search(r'<h1[^>]*>([^<]+?) to ([^<]+?) Taxi\b', h)
    if not m:
        return None
    a, b = m.group(1).strip(), m.group(2).strip()
    miles = re.search(r'([~0-9.]+) ?miles', h)
    mins = re.search(r'(?:about|around|typically) (\d{2,3}) minutes', h)
    fare = re.search(r'[Ff]ixed fares? from &?\u00a3?(?:pound;)?\s*\u00a3?(\d{2,3})', h)
    if not fare:
        fare = re.search(r'from \u00a3(\d{2,3})', h)
    return {'h': h, 'a': a, 'b': b,
            'miles': miles.group(1).lstrip('~') if miles else None,
            'mins': mins.group(1) if mins else None,
            'fare': fare.group(1) if fare else None}

def variant(slug):
    return int(hashlib.md5(slug.encode()).hexdigest(), 16) % 3

CSS = ('<style>/*tgqa1229*/.tg-qa{margin:.4rem 0 1rem}'
       '.tg-q{border:1px solid rgba(125,125,125,.25);border-radius:12px;margin:.5rem 0;'
       'overflow:hidden;background:rgba(125,125,125,.06)}'
       '.tg-q summary{cursor:pointer;list-style:none;padding:.8rem 2.4rem .8rem .95rem;'
       'font-weight:600;position:relative;line-height:1.35}'
       '.tg-q summary::-webkit-details-marker{display:none}'
       '.tg-q summary:after{content:"+";position:absolute;right:.95rem;top:50%;'
       'transform:translateY(-54%);font-size:1.25rem;opacity:.65;transition:transform .18s}'
       '.tg-q[open] summary:after{transform:translateY(-54%) rotate(45deg)}'
       '.tg-q>div{padding:0 .95rem .85rem}.tg-q p{margin:.2rem 0 0}'
       '.tg-go{display:none}@media(max-width:720px){.tg-go{display:flex;position:fixed;'
       'right:14px;bottom:14px;z-index:60;align-items:center;gap:.45rem;'
       'padding:.75rem 1.15rem;border-radius:999px;background:#16a34a;color:#fff;'
       'font-weight:700;text-decoration:none;box-shadow:0 6px 18px rgba(0,0,0,.3);'
       'font-size:.95rem}}</style>')

def build_page(t, fwd_slug, rev_slug):
    A, B = t['a'], t['b']          # forward: A -> B ; we build B -> A
    is_air = any(k in fwd_slug.split('-to-')[1] for k in AIRPORTY)
    v = variant(rev_slug)
    miles = t['miles']; mins = t['mins']; fare = t['fare']
    factline = []
    if miles: factline.append('%s miles' % miles)
    if mins: factline.append('around %s minutes door to door' % mins)
    facts = ' &middot; '.join(factline)
    heroes = [
        'Pre-booked private hire from %s to %s. The fare is agreed when you book, so nothing changes on the day, and your driver is arranged before you land.',
        'A pre-booked car from %s back to %s, with the price settled at booking. No queueing on the day &mdash; the car is arranged in advance.',
        'Booked ahead, priced ahead: private hire from %s to %s with the fare agreed before you travel and a driver arranged in advance.',
    ]
    pickup_air = [
        ('Landing at %s' % B,
         '<p>Your driver tracks the flight, so a delay moves the pickup time rather than costing you the car. For meet and greet, the driver waits in arrivals with a name board; kerbside pickup can be arranged instead if you prefer to come straight out.</p>'),
        ('Your pickup at %s' % B,
         '<p>Flight tracking is standard: the driver watches the arrival time and adjusts. Choose meet and greet and the driver stands in arrivals holding a name board, or arrange a pickup point outside once you have your bags.</p>'),
        ('Arriving at %s' % B,
         '<p>The booking follows your flight, not the clock &mdash; if it lands late the pickup moves with it. Meet and greet in the arrivals hall with a name board is available on every booking.</p>'),
    ]
    pickup_std = [
        ('Your pickup at %s' % B,
         '<p>The driver collects from the agreed point &mdash; a forecourt, an address or an entrance &mdash; at the time you set, and helps with luggage.</p>'),
    ] * 3
    drive = [
        ('The drive to %s' % A,
         '<p>%s%s The driver follows live traffic on the day, so the route can differ from the map\u2019s suggestion.</p>'),
        ('On the road to %s' % A,
         '<p>%s%s Your driver picks the best route for the conditions on the day.</p>'),
        ('Getting to %s' % A,
         '<p>%s%s Routes flex with live traffic; timings are estimates for planning.</p>'),
    ]
    drop = [
        ('Drop-off in %s' % A,
         '<p>Door-to-door: the car takes you to your exact address in %s, not a rank or a drop zone. Cars for groups and luggage are available &mdash; say what you\u2019re carrying when you book.</p>' % A),
        ('Arriving in %s' % A,
         '<p>The journey ends at your door in %s. If you\u2019re travelling as a group or with bulky luggage, mention it at booking and a larger car is arranged.</p>' % A),
        ('Home to %s' % A,
         '<p>You\u2019re dropped at the address you give in %s rather than a set point. Larger vehicles for groups and luggage are available on request.</p>' % A),
    ]
    qa = [
        ('Is the fare from %s to %s fixed?' % (B, A),
         'Yes. The fare is agreed when you book and that is what you pay &mdash; no meter and no surge.'),
        ('What happens if my flight is delayed?' if is_air else 'Can I change my pickup time?',
         'Your driver tracks the flight and the pickup moves with it, at no extra charge.' if is_air
         else 'Yes &mdash; contact us before the pickup and the booking is adjusted.'),
        ('Do you have cars for groups from %s?' % B,
         'Yes, cars for groups and luggage are available; give your party size when booking.'),
    ]
    title = '%s to %s Taxi | Taxi On The Go' % (B, A)
    desc = 'Pre-booked taxi from %s to %s. Fixed fare agreed when you book%s, cars for groups and luggage.' % (
        B, A, (', from \u00a3%s' % fare) if fare else '')
    canon = 'https://taxionthego.co.uk/routes/%s/' % rev_slug
    factsentence = (facts[:1].upper() + facts[1:] + '. ') if facts else ''
    fareline = ('<p><strong>Fixed fares from \u00a3%s.</strong> The exact price for your address and car is confirmed when you book.</p>' % fare) if fare else ''
    pick = pickup_air[v] if is_air else pickup_std[v]
    dr = drive[v]
    dp_ = drop[v]
    qa_html = '<div class="tg-qa">' + ''.join(
        '<details class="tg-q"><summary>%s</summary><div><p>%s</p></div></details>' % (q, a_)
        for q, a_ in qa) + '</div>'
    schema = json.dumps([
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://taxionthego.co.uk/"},
            {"@type": "ListItem", "position": 2, "name": "Routes", "item": "https://taxionthego.co.uk/routes/"},
            {"@type": "ListItem", "position": 3, "name": "%s to %s" % (B, A), "item": canon}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": re.sub(r'&\w+;', ' ', q),
             "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'&\w+;', ' ', a_)}}
            for q, a_ in qa]}
    ], ensure_ascii=False)
    body = (
        '<h1>%s to %s Taxi</h1>'
        '<p class="lede">%s</p>%s'
        '<p><a class="btn" href="/taxionthego-booking/">Get your fixed price</a></p>'
        '<h2>%s</h2>%s'
        '<h2>%s</h2>' % (B, A, heroes[v] % (B, A), fareline, pick[0], pick[1], dr[0])
        + dr[1] % (factsentence, '')
        + '<h2>%s</h2>%s' % (dp_[0], dp_[1])
        + '<h2>Questions</h2>' + qa_html
        + '<div class="tgbox"><p><a href="/routes/%s/">%s to %s (the other way)</a> &middot; '
          '<a href="/routes/">All routes</a> &middot; '
          '<a href="/taxionthego-booking/">Book this journey</a></p></div>' % (fwd_slug, A, B)
    )
    # shell from twin: head up to <main...>, foot from <footer
    th = t['h']
    mhead = re.search(r'[\s\S]*?<main[^>]*>', th)
    mfoot = re.search(r'<footer[\s\S]*$', th)
    if not mhead or not mfoot:
        return None
    head = mhead.group(0)
    foot = mfoot.group(0)
    # swap head fields
    head = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, head)
    head = re.sub(r'(name="description" content=")[^"]*', r'\g<1>' + desc, head)
    head = re.sub(r'(rel="canonical" href=")[^"]*', r'\g<1>' + canon, head)
    head = re.sub(r'(property="og:title" content=")[^"]*', r'\g<1>' + title, head)
    head = re.sub(r'(property="og:description" content=")[^"]*', r'\g<1>' + desc, head)
    head = re.sub(r'(property="og:url" content=")[^"]*', r'\g<1>' + canon, head)
    # drop twin's ld+json blocks; add ours
    head = re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>', '', head)
    head = head.replace('</head>', '<script type="application/ld+json">%s</script></head>' % schema, 1)
    if 'tgqa1229' not in head:
        head = head.replace('</head>', CSS + '</head>', 1)
    page = head + '<div class="w">' + body + '</div></main>' + foot
    if 'class="tg-go"' not in page and '</body>' in page:
        page = page.replace('</body>', '<a class="tg-go" href="/taxionthego-booking/">Fixed price quote &rarr;</a></body>', 1)
    return page

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
createdfh = open(CREATED, 'w', encoding='utf-8') if APPLY else None
built = linked = skipped = nofare = 0
new_urls = []
for slug in sorted(route_slugs):
    m = re.match(r'(.+)-to-(.+)$', slug)
    if not m:
        continue
    rev = m.group(2) + '-to-' + m.group(1)
    if rev in route_slugs or norm(rev) in site_norm:
        continue
    t = parse_twin(slug)
    if not t:
        skipped += 1; continue
    page = build_page(t, slug, rev)
    if not page:
        skipped += 1; continue
    if not t['fare']:
        nofare += 1
    built += 1
    new_urls.append('https://taxionthego.co.uk/routes/%s/' % rev)
    site_norm.add(norm(rev))
    if APPLY:
        d = os.path.join(ROOT, rev)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)
        createdfh.write(d + '\n'); createdfh.flush()
        # link from twin
        tp = os.path.join(ROOT, slug, 'index.html')
        th = t['h']
        if rev not in th and '<div class="tgbox">' in th:
            nh = th.replace('<div class="tgbox"><p>',
                            '<div class="tgbox"><p><a href="/routes/%s/">%s to %s (reverse route)</a> &middot; '
                            % (rev, t['b'], t['a']), 1)
            if nh != th:
                logfh.write(json.dumps({'p': tp, 'o': th}) + '\n'); logfh.flush()
                open(tp, 'w', encoding='utf-8').write(nh)
                linked += 1

# sitemap
sm = SITE + '/sitemap.xml'
if APPLY and new_urls and os.path.exists(sm):
    s = open(sm, encoding='utf-8').read()
    logfh.write(json.dumps({'p': sm, 'o': s}) + '\n'); logfh.flush()
    add = ''.join('<url><loc>%s</loc></url>' % u for u in new_urls if u not in s)
    open(sm, 'w', encoding='utf-8').write(s.replace('</urlset>', add + '</urlset>'))

print('%s: built %d reverse pages (%d without fare line), %d twins linked, %d skipped'
      % ('APPLIED' if APPLY else 'DRY RUN', built, nofare, linked, skipped))
if logfh:
    logfh.close(); createdfh.close()
