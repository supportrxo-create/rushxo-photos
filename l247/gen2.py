#!/usr/bin/env python3
# Generic route-page generator for brands without prices on route pages (Gatwick first).
# usage: gen2.py SITEKEY [--apply] [--rebuild]
import os, re, sys, math, json, html, tarfile, datetime, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
K = sys.argv[1]; APPLY = '--apply' in sys.argv; REBUILD = '--rebuild' in sys.argv
CFG = {
 'gat': dict(root='/docker/gatwick-airporttaxis/site', site='https://gatwick-airporttaxis.com', tpl='gatwick-airport-to-horsham-taxi', tname='Horsham',
             origin='Gatwick Airport', okey='gatwick', o=(51.1537, -0.1821), data='gat_dest', hub='gatwick-airport-destinations', brand='Gatwick Airport Taxis',
             book='/booking/', smap='site-map/index.html', prefix='gatwick-airport-to-', suffix='-taxi', prices=None,
             meet='Your driver meets you in the arrivals hall of the North or South Terminal with a name board, at the same meeting point other pre-booked drivers use. Add your flight number when you book: we track it, a delay moves the pickup, and you get 60 minutes of free waiting after landing.'),
          'hlt': dict(root='/docker/heathrowlicensedtaxis/html', site='https://heathrowlicensedtaxis.co.uk', tpl='heathrow-to-bath', tname='Bath',
             origin='Heathrow Airport', okey='heathrow', o=(51.4700, -0.4543), data='hlt_dest', hub='heathrow-destinations', brand='Heathrow Licensed Taxis',
             book='/booking/', smap='site-map/index.html', prefix='heathrow-to-', suffix='', prices='hlt', top='130px',
             meet='Your driver meets you inside the arrivals hall of your terminal (2, 3, 4 or 5) with a name board, at the same meeting point other pre-booked drivers use. Add your flight number when you book: we track it, a delay moves the pickup, and you get 60 minutes of free waiting after landing.'),
          'ltt': dict(root='/docker/lutontaxitransfers/html', site='https://lutontaxitransfers.co.uk', tpl='luton-airport-to-ampthill-taxi', tname='Ampthill',
             origin='Luton Airport', okey='luton', o=(51.8747, -0.3683), data='dest', hub='luton-airport-destinations', brand='Luton Taxi Transfers',
             book='/booking', smap='site-map/index.html', prefix='luton-airport-to-', suffix='-taxi', prices=None,
             meet='Your driver meets you in the arrivals area with a name board, at the same meeting point other pre-booked drivers use. Add your flight number when you book: we track it, a delay moves the pickup, and you get 60 minutes of free waiting after landing.'),
          'ath-h': dict(root='/docker/airporttaxihire/site', site='https://airporttaxihire.com', tpl='heathrow-to-oxford-taxi', tname='Oxford',
             origin='Heathrow Airport', okey='heathrow', o=(51.4700, -0.4543), data='hlt_dest', hub='heathrow-destinations', brand='Airport Taxi Hire',
             book='/booking/', smap='site-map/index.html', prefix='heathrow-to-', suffix='-taxi', prices=None,
             meet='Your driver meets you inside the arrivals hall of your terminal with a name board, at the same meeting point other pre-booked drivers use. Add your flight number when you book: we track it, a delay moves the pickup, and you get 60 minutes of free waiting after landing.'),
          'ath-g': dict(root='/docker/airporttaxihire/site', site='https://airporttaxihire.com', tpl='gatwick-to-oxford-taxi', tname='Oxford',
             origin='Gatwick Airport', okey='gatwick', o=(51.1537, -0.1821), data='gat_dest', hub='gatwick-destinations', brand='Airport Taxi Hire',
             book='/booking/', smap='site-map/index.html', prefix='gatwick-to-', suffix='-taxi', prices=None,
             meet='Your driver meets you in the arrivals hall of the North or South Terminal with a name board, at the same meeting point other pre-booked drivers use. Add your flight number when you book: we track it, a delay moves the pickup, and you get 60 minutes of free waiting after landing.'),
          'banb': dict(root='/docker/banburytaxis/site', site='https://banburytaxis.com', tpl='banbury-to-bath-taxi', tname='Bath',
             origin='Banbury', okey='banbury', o=(52.0629, -1.3398), data='banb_dest', hub='banbury-destinations', brand='Banbury Taxis',
             book='/book/', smap='site-map/index.html', prefix='banbury-to-', suffix='-taxi', prices=None, minmi=15,
             meet='Your driver collects you from your home, hotel or Banbury station at the agreed time. For return trips from an airport, add your flight number: we track it and you get 60 minutes of free waiting after landing.'),
          'don': dict(root='/docker/taxidoncaster/site', site='https://taxidoncaster.com', tpl='doncaster-to-wembley-taxi', tname='Wembley',
             origin='Doncaster', okey='doncaster', o=(53.5228, -1.1285), data='don_dest', hub='doncaster-destinations', brand='Taxi Doncaster',
             book='/booking/', smap='site-map/index.html', prefix='doncaster-to-', suffix='-taxi', prices=None,
             meet='Your driver collects you from your home, hotel or Doncaster station at the agreed time. For return trips from an airport, add your flight number: we track it and you get 60 minutes of free waiting after landing.'),
}[K]
def PRICES(mi, central):
    if CFG['prices'] != 'hlt': return None
    s = max(83, round(2.0 * mi + 18 + (30 if central else 0)))
    return [('Standard Saloon', '4', '2', s), ('Executive Saloon (E-Class or similar)', '3', '2', round(s * 1.38 + 30)), ('MPV People Carrier', '6', '4', round(s * 1.12 + 7)),
            ('Mercedes V-Class', '7', '6', round(s * 1.38 + 68)), ('8\u20139 Seater Minibus', '8', '8', round(s * 1.15 + 34))]
D = importlib.import_module(CFG['data']).D
R = CFG['root']; O = CFG['origin']; E = html.escape
T = open(f"{R}/{CFG['tpl']}/index.html", encoding='utf-8').read()
WA = (re.search(r'https://wa\.me/(\d+)', T) or [None, ''])[1]
existing = os.listdir(R)
OURS = set()
for e in existing:
    if e.startswith(CFG['prefix']) and os.path.isfile(f'{R}/{e}/index.html'):
        try:
            if f"/{CFG['hub']}/" in open(f'{R}/{e}/index.html', encoding='utf-8').read(): OURS.add(e)
        except Exception: pass
SUF = ('-terminal-5', '-airport', '-station', '-stadium', '-racecourse', '-ferry-port', '-cruise-port', '-port', '-international', '-eurotunnel', '-upon-thames')
def core(s):
    for x in SUF:
        if s.endswith(x): return s[:-len(x)]
    return s
FORCE = set(next((a.split('=',1)[1].split(',') for a in sys.argv if a.startswith('--force=')), []))
def taken(slug):
    if slug in FORCE: return None
    c = core(slug); ok = CFG['okey']
    for e in existing:
        n = e.replace('.html', '')
        if REBUILD and e in OURS: continue
        if n == CFG['prefix'] + slug + CFG['suffix']: return e
        if (n.startswith(ok) and re.search(r'-to-' + re.escape(c) + r'(-|$)', n)) or (n.startswith(c + '-') and ok in n and '-to-' + ok in n):
            return e
    return None
def span(h):
    i = h.find('<main')
    if i < 0: i = h.find(CFG.get('start', '<div class="breadcrumb"'))
    for m in ['<footer', '<!--smap1226-->', '</body>']:
        k = h.find(m, i)
        if k > 0: return i, k
    return i, len(h)
def miles(lat, lon, central):
    a = math.radians; o = CFG['o']
    d = 2 * 3958.8 * math.asin(math.sqrt(math.sin(a(lat - o[0]) / 2) ** 2 + math.cos(a(o[0])) * math.cos(a(lat)) * math.sin(a(lon - o[1]) / 2) ** 2))
    return max(3, round(d * (1.35 if central else 1.25)))
def mins(mi, central):
    v = ((mi * 1.2 + 25) if mi > 45 else (mi * 1.9 + 15)) if central else ((mi * 1.15 + 15) if mi > 40 else (mi * 1.3 + 8))
    return round(v / 5) * 5
def hm(m):
    h, r = divmod(m, 60)
    return f'{r} minutes' if not h else f'{h} hour{"s" if h > 1 else ""}' + (f' {r} minutes' if r else '')
KIND = {'airport': 'We drop you at the departures set-down for your terminal; any airport drop-off charge is included in your fixed price.',
        'port': 'We take you to the check-in or terminal entrance for your sailing, and plan the journey around the check-in cut-off.',
        'venue': 'For events we follow the organisers\u2019 traffic plan and agree a clear meeting point for your return trip.',
        'station': 'We use the station\u2019s official set-down, a short walk from the ticket hall.',
        'city': 'We take you door to door: give us the full address or hotel name when you book.',
        'town': 'We take you door to door: give us the full address when you book.'}
def build(slug, name, lat, lon, kind, roads, note, drops, central):
    mi = miles(lat, lon, central); m = mins(mi, central)
    url = f"/{CFG['prefix']}{slug}{CFG['suffix']}/"
    title = f'{O} to {name} Taxi | Fixed Fare' + (', Meet & Greet' if 'Airport' in O else ', Door to Door') + f' | {CFG["brand"]}'
    desc = f'Pre-booked fixed-fare taxi from {O} to {name}: about {mi} miles, {hm(m)}. Meet and greet in arrivals, flight tracking, 60 minutes free waiting, 24/7.'
    h = T.replace(CFG['tpl'], f"{CFG['prefix']}{slug}{CFG['suffix']}")
    PR = PRICES(mi, central)
    if PR: title = f'{O.replace(" Airport", "")} to {name} Taxi | Fixed Fare from \u00a3{PR[0][3]} | 24/7'
    i, k = span(h)
    head, tail = h[:i], h[k:]
    head = re.sub(r'<title>.*?</title>', f'<title>{E(title)}</title>', head, 1, re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda x: x.group(1) + E(desc), head, 1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda x: x.group(1) + E(desc), head, 1)
    head = head.replace(CFG['tname'], name)
    head = re.sub(r'<script type="application/ld\+json">\s*\{"@context": ?"https://schema.org", ?"@type": ?"FAQPage".*?</script>', '', head, flags=re.S)
    faq = [
     (f'How long does a taxi from {O} to {name} take?', f'It is about {mi} miles, usually {hm(m)} in normal traffic, mainly via the {roads}. Rush hours and event days can add time.'),
     (f'How much is a taxi from {O} to {name}?', (f'A standard saloon is from \u00a3{PR[0][3]} one way, an MPV from \u00a3{PR[2][3]} and an 8\u20139 seater minibus from \u00a3{PR[4][3]}. ' if PR else '') + 'You get one fixed price for the whole car when you book, including airport charges' + (' and the Congestion Charge where it applies' if central else '') + '. Enter your journey on the booking page to see it before you pay.'),
     (f'Where will I meet my driver at {O}?', CFG['meet']),
     ('What if my flight is delayed or lands late at night?', 'We track your flight and move the pickup to match, at no extra charge. We run 24 hours a day.'),
     ('Can I book from outside the UK?', 'Yes. Book and pay online from anywhere with an international card; you get an email confirmation with your fixed price before you fly.'),
     (f'Can you take a family or group with lots of luggage to {name}?', 'Yes. Choose an MPV or a larger vehicle when you book; the booking page shows passenger and luggage space for each one.'),
    ]
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    head = head.replace('</head>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></head>', 1)
    wa = f'<a style="display:inline-block;padding:.75rem 1.4rem;border-radius:999px;background:#25d366;color:#fff;font-weight:800;text-decoration:none" href="https://wa.me/{WA}?text=' + E(f'Hi, I\'d like a fixed quote for {O} to {name}'.replace(' ', '%20')) + '" target="_blank" rel="noopener">WhatsApp quote</a>' if WA else ''
    dl = ''.join(f'<li>{E(d)}</li>' for d in drops)
    fq = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq)
    q = name.replace(' ', '+')
    main = (f'<main id="top"><style>.rt h2{{margin:1.6rem 0 .5rem}}.rt details{{margin:.4rem 0}}</style><div class="rt" style="display:block;max-width:960px;margin:0 auto;padding:{CFG.get('top', '1.5rem')} 1rem 1.5rem">'
      f'<p class="sm"><a href="/">Home</a> › <a href="/{CFG["hub"]}/">{E(O)} destinations</a> › {E(O)} to {E(name)} Taxi</p>'
      f'<h1>{E(O)} to {E(name)} Taxi</h1><p class="meta">~{mi} miles · around {hm(m)} door to door</p>'
      '<p style="display:flex;flex-wrap:wrap;gap:8px;margin:.8rem 0">' + ''.join(f'<span style="border:1px solid #c9a95c;border-radius:999px;padding:4px 12px;font-size:.9rem">{c}</span>' for c in (['Fixed fare, no surge', 'Meet &amp; greet', 'Flight tracking', '60 min free airport waiting'] if 'Airport' in O else ['Fixed fare, no surge', 'Door to door', 'Licensed drivers', 'Free cancellation up to 24h'])) + '</p>'
      f'<p style="display:flex;gap:12px;flex-wrap:wrap;margin:1rem 0 1.5rem"><a href="{CFG["book"]}" style="display:inline-block;padding:.75rem 1.4rem;border-radius:999px;background:#c9a95c;color:#0f1a2e;font-weight:800;text-decoration:none">Get your fixed price</a> {wa}</p>'
      f'<h2>The journey to {E(name)}</h2><p>It is about {mi} miles from {E(O)} to {E(name)}, normally {hm(m)} in light traffic, usually via the {E(roads)}. {E(note)}</p>'
      + (f'<h2>Drop-off points at {E(name)}</h2><ul>{dl}</ul>' if drops else '') + f'<p>{KIND[kind]}</p>'
      + (f'<h2>Meet and greet at {E(O)}</h2>' if 'Airport' in O else '<h2>Your pickup</h2>') + f'<p>{E(CFG["meet"])}</p>'
      + (f'<h2>{E(O)} to {E(name)} taxi prices</h2><table style="width:100%;border-collapse:collapse"><thead><tr><th style="text-align:left">Vehicle</th><th>Passengers</th><th>Large cases</th><th style="text-align:right">Fare</th></tr></thead><tbody>' + ''.join(f'<tr><td>{E(v)}</td><td style="text-align:center">{a}</td><td style="text-align:center">{b}</td><td style="text-align:right"><b>from &pound;{c}</b></td></tr>' for v, a, b, c in PR) + '</tbody></table><p style="font-size:.9rem;opacity:.8">One-way fares for a weekday daytime pickup; your exact fixed price is shown before you pay.</p>' if PR else '') +
      f'<h2>Your fixed price</h2><p>You see one fixed price for the whole car before you pay, with no meter and no surge pricing.' + (' It includes airport charges' if 'Airport' in O or kind == 'airport' else ' It includes any tolls and charges on the way') + (' and the Congestion Charge where it applies' if central else '') + '. Free cancellation up to 24 hours before pickup.</p>'
      f'<h2>Going the other way</h2><p>We also drive from {E(name)} to {E(O)}: enter the journey the other way round on the <a href="{CFG["book"]}">booking page</a>.</p>'
      f'<h2>Frequently asked questions</h2>{fq}'
      f'<p><a href="/{CFG["hub"]}/">All {E(O)} destinations</a> · <a href="/site-map/">Site map</a></p></div>'
      f'<section style="max-width:980px;margin:1.8rem auto;padding:0 1.3rem" class="rmap1226"><h2>Route map: {E(O)} to {E(name)}</h2>'
      f'<iframe title="Map of the route from {E(O)} to {E(name)}" src="https://maps.google.com/maps?saddr={E(O.replace(" ", "+"))}&amp;daddr={E(q)}%2C+UK&amp;output=embed" width="100%" height="340" style="border:0;border-radius:12px;display:block" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>'
      f'<p style="font-size:.85rem;opacity:.75;margin:.5rem 0 0">Map for guidance; your driver follows live traffic on the day.</p></section></main>')
    return url, head + main + tail, mi, m
new, skipped = [], []
for row in D:
    if not row[5]: continue
    if miles(row[2], row[3], row[8]) < CFG.get('minmi', 0): skipped.append((row[0], 'under min miles')); continue
    t = taken(row[0])
    if t: skipped.append((row[0], t)); continue
    new.append((row,) + build(*row))
print('NEW', len(new), 'SKIPPED', len(skipped), skipped)
for row, url, page, mi, m in new: print(f'{mi:4} mi {hm(m):>20}  {url}')
G = {'airport': 'Airports', 'port': 'Ports and ferries', 'city': 'Cities and London districts', 'town': 'Towns', 'venue': 'Venues and events', 'station': 'London stations'}
items = {}
for row, url, page, mi, m in new: items.setdefault(row[4], []).append(f'<li><a href="{url}">{E(O)} to {E(row[1])}</a> · {mi} miles, about {hm(m)}</li>')
hubm = (f'<main id="top"><div class="rt" style="display:block;max-width:960px;margin:0 auto;padding:{CFG.get('top', '1.5rem')} 1rem 1.5rem"><p class="sm"><a href="/">Home</a> › {E(O)} destinations</p>'
  f'<h1>Taxis from {E(O)} to airports, cities, ports and venues</h1><p>Fixed-price, pre-booked transfers from {E(O)} with meet and greet in arrivals and flight tracking.</p>'
  + ''.join(f'<h2>{G[k]}</h2><ul>{"".join(v)}</ul>' for k, v in items.items()) +
  f'<p>Not listed? <a href="{CFG["book"]}">Get a fixed price for any address</a>.</p></div></main>')
_i, _k = span(T); hub = T[:_i] + hubm + T[_k:]
hub = hub.replace(CFG['tpl'], CFG['hub'])
hub = re.sub(r'<title>.*?</title>', f'<title>{E(O)} Taxi Destinations | Fixed Fares 24/7 | {E(CFG["brand"])}</title>', hub, 1, re.S)
hub = re.sub(r'(<meta name="description" content=")[^"]*', lambda x: x.group(1) + E(f'Fixed-fare taxis from {O} to airports, cities, ports, stadiums and London stations. Meet and greet, flight tracking, 24/7.'), hub, 1)
hub = re.sub(r'<script type="application/ld\+json">.*?</script>', '', hub, flags=re.S).replace(CFG['tname'], 'UK destinations')
if APPLY:
    os.makedirs(f'/root/px/new_{K}', exist_ok=True)
    keep = [p for p in ['sitemap.xml', 'index.html', CFG['smap']] if os.path.exists(f'{R}/{p}')]
    with tarfile.open(f'/root/px/new_{K}/pre.tgz', 'w:gz') as t:
        for p in keep: t.add(f'{R}/{p}')
    for row, url, page, mi, m in new:
        if os.path.exists(R + url + 'index.html') and f"/{CFG['hub']}/" not in open(R + url + 'index.html', encoding='utf-8').read(): print('KEEP existing', url); continue
        os.makedirs(R + url, exist_ok=True); open(R + url + 'index.html', 'w', encoding='utf-8').write(page)
    os.makedirs(f"{R}/{CFG['hub']}", exist_ok=True); open(f"{R}/{CFG['hub']}/index.html", 'w', encoding='utf-8').write(hub)
    urls = [f"/{CFG['hub']}/"] + [x[1] for x in new]; today = datetime.date.today().isoformat()
    sm = open(f'{R}/sitemap.xml', encoding='utf-8').read()
    if '<sitemapindex' in sm:
        open(f'{R}/sitemap-destinations.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{CFG["site"]}{u}</loc><lastmod>{today}</lastmod></url>' for u in urls) + '</urlset>')
        if 'sitemap-destinations.xml' not in sm: sm = sm.replace('</sitemapindex>', f'<sitemap><loc>{CFG["site"]}/sitemap-destinations.xml</loc><lastmod>{today}</lastmod></sitemap></sitemapindex>')
    else:
        sm = sm.replace('</urlset>', ''.join(f'<url><loc>{CFG["site"]}{u}</loc><lastmod>{today}</lastmod></url>' for u in urls if CFG['site'] + u + '<' not in sm) + '</urlset>')
    open(f'{R}/sitemap.xml', 'w', encoding='utf-8').write(sm)
    link = f'<p style="max-width:1100px;margin:16px auto;padding:0 20px"><a href="/{CFG["hub"]}/">All {E(O)} destinations: airports, cities, ports and venues</a></p>'
    for p in ['index.html', CFG['smap']]:
        fp = f'{R}/{p}'
        if not os.path.exists(fp): continue
        x = open(fp, encoding='utf-8').read()
        if f'/{CFG["hub"]}/' in x: continue
        i = x.rfind('<footer'); x = x[:i] + link + x[i:] if i > 0 else x.replace('</body>', link + '</body>')
        open(fp, 'w', encoding='utf-8').write(x)
    print('APPLIED')
else:
    open(f'/root/px/{K}-sample.html', 'w').write(new[0][2] if new else ''); print('DRY')
