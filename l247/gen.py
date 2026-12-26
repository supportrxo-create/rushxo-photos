#!/usr/bin/env python3
# l247 new route pages: Luton Airport -> destination. Template = luton-airport-to-reading-taxi.
# Skips any destination that already has a page or redirect. --apply writes; backups /root/px/l247new/
import os, re, sys, math, json, glob, html, tarfile, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dest import D
APPLY = '--apply' in sys.argv
R = '/docker/lutontaxi247/html'; SITE = 'https://lutontaxi247.com'
CONF = open('/docker/lutontaxi247/nginx/default.conf').read()
T = open(R + '/luton-airport-to-reading-taxi/index.html', encoding='utf-8').read()
LTN = (51.8747, -0.3683)
existing = set(os.listdir(R))
FORCE = set(next((a.split('=',1)[1].split(',') for a in sys.argv if a.startswith('--force=')), []))
def taken(slug):
    if slug in FORCE: return None
    s = slug.replace('-station', '').replace('-international', '')
    for e in existing:
        if '--rebuild' in sys.argv and e == 'luton-airport-to-' + slug + '-taxi' and 'luton-airport-destinations' in open(R + '/' + e + '/index.html', encoding='utf-8').read(): continue
        if e.endswith('-to-' + slug + '-taxi') or e.startswith(slug + '-to-luton') or e == 'luton-to-' + slug + '-taxi':
            return e
        if s != slug and (e.endswith('-to-' + s + '-taxi') or e.startswith(s + '-to-luton')):
            return e
    if '/luton-airport-to-%s-taxi/' % slug in CONF: return 'nginx'
    return None
def miles(lat, lon, central):
    a = math.radians
    d = 2 * 3958.8 * math.asin(math.sqrt(math.sin(a(lat - LTN[0]) / 2) ** 2 + math.cos(a(LTN[0])) * math.cos(a(lat)) * math.sin(a(lon - LTN[1]) / 2) ** 2))
    return round(d * (1.32 if central else 1.22))
def mins(mi, central):
    if central: return round((mi * 1.6 + 12) / 5) * 5
    return round(((mi * 1.15 + 15) if mi > 40 else (mi * 1.2 + 8)) / 5) * 5
def hm(m):
    h, r = divmod(m, 60)
    if not h: return f'{r} minutes'
    return f'{h} hour{"s" if h > 1 else ""}' + (f' {r} minutes' if r else '')
def fares(mi, central):
    s = max(73, round(47 + 1.83 * mi + (55 if central else 0)))
    e = s + max(22, round(0.125 * s))
    return {'Saloon': s, 'Estate': e, 'Executive': round(s * 1.32 + 41), 'MPV': e, 'V-Class': round(s * 1.22 + 99),
            '9-Seater': round(s * 1.03 + 54), '16-Seater': round(s * 1.57 + 72)}
SEATS = {'Saloon': ('4', '2'), 'Estate': ('4', '4'), 'Executive': ('3', '2'), 'MPV': ('6', '4'), 'V-Class': ('7', '5'), '9-Seater': ('8 + driver', 'Ask us'), '16-Seater': ('16', '12')}
KIND_DROP = {
 'airport': 'We drop you at the departures set-down for your terminal and the price includes any airport drop-off charge.',
 'venue': 'For events we follow the organisers\u2019 traffic plan and agree a clear meeting point for your return trip before you leave the car.',
 'station': 'We use the station\u2019s official set-down, so you are a short walk from the ticket hall.',
 'city': 'We take you door to door: give us the full address or hotel name when you book.',
 'town': 'We take you door to door: give us the full address when you book.'}
def build(slug, name, lat, lon, kind, roads, note, drops, central):
    mi = miles(lat, lon, central); m = mins(mi, central); f = fares(mi, central); s = f['Saloon']
    url = f'/luton-airport-to-{slug}-taxi/'; E = html.escape
    img = 'london.webp' if central else ('birmingham.webp' if 'birmingham' in slug else 'departures.webp' if kind == 'airport' else 'hero.webp')
    title = f'Luton Airport to {name} Taxi | Fixed Price from \u00a3{s} | Luton Taxi 247'
    desc = f'Fixed-price taxi from Luton Airport to {name}: about {mi} miles, {hm(m)}. Saloon from \u00a3{s}, MPV from \u00a3{f["MPV"]}. Meet and greet, flight tracking, 24/7.'
    h = T.replace('luton-airport-to-reading-taxi', f'luton-airport-to-{slug}-taxi')
    h = re.sub(r'<title>.*?</title>', f'<title>{E(title)}</title>', h, 1, re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda x: x.group(1) + E(desc), h, 1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda x: x.group(1) + E(title), h, 1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda x: x.group(1) + E(desc), h, 1)
    i = h.find('<main'); j = h.find('</main>')
    head, tail = h[:i], h[j:]
    head = head.replace('Reading', name)
    # JSON-LD: drop template FAQ, rebuild Service + Breadcrumb names
    head = re.sub(r'<script type="application/ld\+json">\{"@context": ?"https://schema.org", ?"@type": ?"FAQPage".*?</script>', '', head, flags=re.S)
    tail = re.sub(r'<script type="application/ld\+json">\{"@context": ?"https://schema.org", ?"@type": ?"FAQPage".*?</script>', '', tail, flags=re.S)
    tail = re.sub(r'<!--enrich1225-->\s*<section\b.*?</section>', '', tail, 1, re.S)
    tail = tail.replace('Reading', name)
    faq = [
     (f'How much is a taxi from Luton Airport to {name}?', f'A saloon costs from \u00a3{s} one way, an MPV from \u00a3{f["MPV"]} and a nine-seater (8 passengers plus driver) from \u00a3{f["9-Seater"]}. The price is fixed when you book and includes the airport charge' + (' and the Congestion Charge where it applies.' if central else '.')),
     (f'How long does the journey from Luton Airport to {name} take?', f'It is about {mi} miles, usually {hm(m)} in normal traffic, mainly via the {roads}. Weekday rush hours and event days can add time.'),
     ('Where will I meet my driver at Luton Airport?', 'Your driver meets you in the arrivals area with a name board, at the same meeting point other pre-booked drivers use. Add your flight number when you book: we track it, and you get 60 minutes of free waiting after landing for passport control and bags.'),
     ('What if my flight is delayed or lands late at night?', 'We track your flight and move the pickup to match, at no extra charge. We run 24 hours a day, so a flight landing after midnight is no problem.'),
     ('Can I book from outside the UK?', 'Yes. You can book and pay online from anywhere with an international card, and you get an email confirmation with your fixed price before you fly.'),
     (f'Can you take a family or group with lots of luggage to {name}?', 'Yes. An MPV takes 6 passengers and 4 large cases, a V-Class 7 passengers and 5 cases, and our 16-seater takes 16 passengers and 12 cases.'),
    ]
    faqld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    head = head.replace('</head>', '<script type="application/ld+json">' + json.dumps(faqld, ensure_ascii=False) + '</script></head>', 1)
    rows = ''.join(f'<tr><td>{v}</td><td>{SEATS[v][0]}</td><td>{SEATS[v][1]}</td><td><b>from \u00a3{p}</b></td></tr>' for v, p in f.items())
    dl = ''.join(f'<li>{E(d)}</li>' for d in drops)
    fq = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq)
    book = f'/booking#pu=ltn-apt&drl={E(name.replace(" ", "%20"))}&drla={lat}&drlo={lon}'
    main = (f'<main id="top"><section class="page-hero band hasph" data-mark="LTN"><div class="wrap"><div class="ptxt"><div class="crumbs"><a href="/">Home</a> / <a href="/luton-airport-destinations/">Luton Airport destinations</a> / Luton Airport to {E(name)} taxi</div>'
      f'<h1>Luton Airport to {E(name)} taxi</h1><p class="lead">A fixed-price taxi from Luton Airport to {E(name)}, from \u00a3{s} one way. Your driver meets you in arrivals and tracks your flight.</p>'
      f'<div class="cta-row"><a class="btn btn-gold" href="{book}">Get my fixed price</a></div></div>'
      f'<div class="hph"><img loading="lazy" src="/assets/img/{img}" alt="Luton Airport to {E(name)} taxi" fetchpriority="high"><span class="hbadge">Luton Airport \u2192 {E(name)}</span></div></div></section>'
      f'<section class="s band"><div class="wrap"><div class="facts"><div><b>\u00a3{s}</b><span>Saloon, one way</span></div><div><b>\u00a3{f["9-Seater"]}</b><span>9-Seater (8 passengers + driver), one way</span></div><div><b>{mi} mi</b><span>Road distance</span></div><div><b>~{hm(m)}</b><span>Typical journey time</span></div></div>'
      f'<div class="two"><div class="prose"><h2>The journey to {E(name)}</h2><p>It is about {mi} miles from the terminal to {E(name)}, normally {hm(m)} in light traffic, usually via the {E(roads)}. {E(note)}</p>'
      + (f'<h2>Drop-off points at {E(name)}</h2><ul>{dl}</ul>' if drops else '') +
      f'<p>{KIND_DROP[kind]}</p>'
      f'<h2>Meet and greet at arrivals</h2><p>Your driver meets you in the arrivals area with a name board, at the same meeting point other pre-booked drivers use, so there is no taxi queue and no hunting for a car. Add your flight number when you book: we track it, a delay moves the pickup, and you get 60 minutes of free waiting after landing.</p>'
      f'<h2>Fixed prices, one way</h2><div class="tblwrap"><table class="ptab"><thead><tr><th>Vehicle</th><th>Seats</th><th>Large cases</th><th>Fixed price</th></tr></thead><tbody>{rows}</tbody></table></div>'
      f'<p class="note">Prices are for a weekday daytime pickup and include the airport charge' + (' and the Congestion Charge where it applies' if central else '') + '. Early mornings, Friday and weekend departures, and peak periods can carry a supplement, which is added to the price you see before you pay.</p>'
      f'<h2>Going the other way</h2><p>The same fixed price applies from {E(name)} to Luton Airport. Many guests book both directions together and save 5% on a return.</p>'
      f'<h2>How to book</h2><p>Enter your pickup and drop-off on the <a href="/booking">booking page</a>, choose a vehicle and pay online. Our team speaks English, Hindi, Urdu and Arabic, and you can call or WhatsApp us at any hour.</p>'
      f'<h2>Frequently asked questions</h2>{fq}'
      f'<p><a href="/luton-airport-destinations/">All Luton Airport destinations</a> \u00b7 <a href="/airport-taxis/luton/">Luton Airport taxis</a> \u00b7 <a href="/luton-airport-taxi-prices/">Luton Airport prices</a></p>'
      f'</div></div></div></section>')
    return url, head + main + tail, mi, s
new = []; skipped = []
for row in D:
    slug, name, lat, lon, kind, roads, note, drops, central = row
    if not roads: continue
    t = taken(slug)
    if t: skipped.append((slug, t)); continue
    new.append((row,) + build(*row))
print('NEW', len(new), 'SKIPPED', len(skipped), skipped)
for row, url, page, mi, s in new[:200]: print(f'{mi:4} mi  \u00a3{s:4}  {url}')
# hub page
groups = {'airport': 'Airports', 'city': 'Cities and London districts', 'town': 'Towns', 'venue': 'Venues, events and days out', 'station': 'London stations'}
items = {}
for row, url, page, mi, s in new: items.setdefault(row[4], []).append(f'<li><a href="{url}">Luton Airport to {html.escape(row[1])}</a> <span class="note">{mi} mi \u00b7 from \u00a3{s}</span></li>')
hub_main = ('<main id="top"><section class="page-hero band" data-mark="LTN"><div class="wrap"><div class="ptxt"><div class="crumbs"><a href="/">Home</a> / Luton Airport destinations</div><h1>Taxis from Luton Airport to cities, airports, venues and stations</h1>'
  '<p class="lead">Fixed-price transfers from Luton Airport across the UK, with meet and greet in arrivals and flight tracking. Every price is one way for a saloon; MPVs, V-Class and minibuses are also available.</p></div></div></section><section class="s band"><div class="wrap"><div class="prose">'
  + ''.join(f'<h2>{groups[k]}</h2><ul>{"".join(v)}</ul>' for k, v in items.items()) +
  '<p>Not listed? <a href="/booking">Get a fixed price for any address</a>. See also <a href="/long-distance-taxis/">long-distance taxis</a>, <a href="/cruise-taxis/">cruise port taxis</a> and <a href="/taxi-to-luton-airport/">taxis to Luton Airport</a>.</p></div></div></section>')
hub = re.sub(r'<main.*?</main>', lambda x: hub_main + '</main>', T, 1, re.S)
hub = hub.replace('luton-airport-to-reading-taxi/', 'luton-airport-destinations/')
hub = re.sub(r'<title>.*?</title>', '<title>Luton Airport Taxi Destinations | Fixed Prices 24/7 | Luton Taxi 247</title>', hub, 1, re.S)
hub = re.sub(r'(<meta name="description" content=")[^"]*', r'\1Fixed-price taxis from Luton Airport to UK cities, airports, stadiums, venues and London stations. Meet and greet, flight tracking, 24/7.', hub, 1)
hub = re.sub(r'<script type="application/ld\+json">\{"@context": ?"https://schema.org", ?"@type": ?"(FAQPage|Service|BreadcrumbList)".*?</script>', '', hub, flags=re.S)
hub = hub.replace('Reading', 'UK destinations')
if APPLY:
    stamp = datetime.date.today().isoformat()
    os.makedirs('/root/px/l247new', exist_ok=True)
    with tarfile.open('/root/px/l247new/pre.tgz', 'w:gz') as t:
        for p in ['sitemap.xml', 'index.html', 'site-map/index.html']: t.add(R + '/' + p)
    for row, url, page, mi, s in new:
        d = R + url
        if os.path.exists(d + 'index.html') and 'luton-airport-destinations' not in open(d + 'index.html', encoding='utf-8').read(): print('KEEP existing', url); continue
        os.makedirs(d, exist_ok=True); open(d + 'index.html', 'w', encoding='utf-8').write(page)
    os.makedirs(R + '/luton-airport-destinations', exist_ok=True)
    open(R + '/luton-airport-destinations/index.html', 'w', encoding='utf-8').write(hub)
    sm = open(R + '/sitemap.xml', encoding='utf-8').read()
    add = ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{stamp}</lastmod></url>' for u in ['/luton-airport-destinations/'] + [x[1] for x in new] if SITE + u not in sm)
    open(R + '/sitemap.xml', 'w', encoding='utf-8').write(sm.replace('</urlset>', add + '</urlset>'))
    link = '<li><a href="/luton-airport-destinations/">All Luton Airport destinations</a></li>'
    for p in ['index.html', 'site-map/index.html']:
        x = open(R + '/' + p, encoding='utf-8').read()
        if '/luton-airport-destinations/' not in x:
            x2 = x.replace('<h2>Other areas and routes we cover</h2>', '<h2>Other areas and routes we cover</h2><p><a href="/luton-airport-destinations/">All Luton Airport destinations: cities, airports, venues and stations</a></p>', 1)
            if x2 == x: x2 = re.sub(r'(<main[^>]*>)', r'\1' + '<p style="max-width:1100px;margin:16px auto;padding:0 20px"><a href="/luton-airport-destinations/">All Luton Airport destinations: cities, airports, venues and stations</a></p>', x, 1)
            open(R + '/' + p, 'w', encoding='utf-8').write(x2)
    print('APPLIED')
else:
    open('/root/px/l247-sample.html', 'w').write(new[0][2] if new else '')
    print('DRY')
