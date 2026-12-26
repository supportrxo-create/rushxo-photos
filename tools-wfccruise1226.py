#!/usr/bin/env python3
"""woodfordchauffeurcars.co.uk: "<town> to Southampton Cruise Terminal" pages for WFC towns that lack one (2026-12-26).

Facts on each page come from real sources, never from the copywriter:
  - road distance and the roads followed: OSRM driving route, town -> Southampton Western Docks
  - fares: the site's own /fare-engine.js run in node (F.price == woodPrice, the booking-page formula;
           verified: Reading->Heathrow 28.7 mi gives the published GBP 97)
  - town data: data-cityhubs1226.json (areas, tip); cruise-day copy: data-wfccruise1226.json (DeepSeek, number-free)
Usage: python3 tools-wfccruise1226.py [--apply]          Backups/caches: /root/px/wfccruise1226/
"""
import os, re, sys, json, html, time, glob, shutil, subprocess, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = '/var/www/woodfordchauffeurcars.co.uk'; HOST = 'https://www.woodfordchauffeurcars.co.uk'
BK = '/root/px/wfccruise1226'; os.makedirs(BK, exist_ok=True)
APPLY = '--apply' in sys.argv
E = html.escape
CITY = json.load(open(os.path.join(HERE, 'data-cityhubs1226.json'), encoding='utf-8'))
CR = json.load(open(os.path.join(HERE, 'data-wfccruise1226.json'), encoding='utf-8'))
DOCK = (50.8990, -1.4120)   # Southampton Western Docks (Mayflower / City / Ocean terminals area)
UA = {'User-Agent': 'WoodfordChauffeurCars-pages/1.0 (+https://www.woodfordchauffeurcars.co.uk)'}
def get(url):
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode())
def jl(p, d):
    try: return json.load(open(p))
    except Exception: return d

# ---------- geo ----------
GEO = jl(BK + '/geo.json', {}); old = jl('/root/px/rxbuild1226/geo.json', {})
towns = [t for t in CR if t in CITY and not os.path.isfile('%s/%s-to-southampton-cruise-terminal.html' % (ROOT, t))]
for t in towns:
    if t in GEO: continue
    if t in old and old[t].get('lat'):
        GEO[t] = {'lat': old[t]['lat'], 'lon': old[t]['lon']}; continue
    q = '%s, %s, United Kingdom' % (CITY[t]['name'], CITY[t]['county'] if CITY[t]['county'] not in ('Region',) else '')
    try:
        r = get('https://nominatim.openstreetmap.org/search?format=json&limit=1&q=' + urllib.parse.quote(q))
        if r: GEO[t] = {'lat': float(r[0]['lat']), 'lon': float(r[0]['lon'])}
    except Exception as e:
        print('geo fail', t, e)
    time.sleep(1.1)
json.dump(GEO, open(BK + '/geo.json', 'w'))

# ---------- OSRM ----------
RT = jl(BK + '/osrm.json', {})
def roads(steps):
    seq = []
    for s in steps:
        for ref in (s.get('ref') or '').split(';'):
            ref = ref.strip().replace(' ', '')
            if re.fullmatch(r'(M\d{1,3}|A\d{1,3}(\(M\))?)', ref) and ref not in seq:
                seq.append(ref)
    major = [r for r in seq if r.startswith('M') or len(r) <= 3]
    return major[:5]
for t in towns:
    if t in RT or t not in GEO: continue
    g = GEO[t]
    try:
        r = get('https://router.project-osrm.org/route/v1/driving/%f,%f;%f,%f?overview=false&steps=true' % (g['lon'], g['lat'], DOCK[1], DOCK[0]))
        leg = r['routes'][0]['legs'][0]
        RT[t] = {'mi': round(r['routes'][0]['distance'] / 1609.344, 1), 'roads': roads(leg['steps'])}
    except Exception as e:
        print('osrm fail', t, e)
    time.sleep(0.4)
json.dump(RT, open(BK + '/osrm.json', 'w'))

# ---------- fares (node + live fare engine) ----------
VEH = ['Saloon', 'MPV', 'Executive', '9 Seater', 'V Class']
inp = {t: {'mi': RT[t]['mi'], 'pu': CITY[t]['name'] + ', UK'} for t in towns if t in RT}
json.dump(inp, open(BK + '/fare-in.json', 'w'))
js = ("const F=require('%s/fare-engine.js');const I=require('%s/fare-in.json');const V=%s;const O={};"
      "for(const t in I){O[t]={};for(const v of V){try{O[t][v]=[F.price(v,I[t].mi,I[t].pu,'Southampton Cruise Terminal, Southampton, UK',false).total,"
      "F.price(v,I[t].mi,I[t].pu,'Southampton Cruise Terminal, Southampton, UK',true).total]}catch(e){}}}console.log(JSON.stringify(O));") % (ROOT, BK, json.dumps(VEH))
FARES = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)

# ---------- copy helpers ----------
ROAD = re.compile(r'\b[AM]\d{1,4}\b')
def neutral(s, fallback=''):
    """Drop every sentence that names a road (road names on the page come only from OSRM)."""
    keep = [x for x in re.split(r'(?<=[.!?])\s+', s.strip()) if x and not ROAD.search(x) and not re.search(r'(?i)\b(monitor|track|guarantee|always|never late|free)', x)]
    return ' '.join(keep) if keep else fallback
def roadlist(rs):
    return rs[0] if len(rs) == 1 else ', '.join(rs[:-1]) + ' and ' + rs[-1]

SHELL = open(ROOT + '/routes-to-heathrow.html', encoding='utf-8').read()
def build(path, title, desc, main, ld):
    h = SHELL
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*"\s*/?>', '<meta name="description" content="%s">' % E(desc), h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*"\s*/?>', '<link rel="canonical" href="%s">' % (HOST + path), h, count=1)
    for k, v in (('og:title', title), ('og:description', desc), ('og:url', HOST + path)):
        h = re.sub(r'<meta property="%s" content="[^"]*"\s*/?>' % k, '<meta property="%s" content="%s">' % (k, E(v)), h, count=1)
    h = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?"(BreadcrumbList|FAQPage|ItemList|CollectionPage|WebPage|ImageObject)"(?:(?!</script>).)*?</script>', '', h, flags=re.S)
    h = h.replace('</head>', ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld) + '\n</head>', 1)
    i, j = h.index('<main'), h.index('</main>')
    h = h[:i] + re.match(r'<main[^>]*>', h[i:]).group(0) + main + h[j:]
    assert h.count('<title>') == 1 and (HOST + path) in h
    return h

CSS = ('<style id="wfccruise1226">.cr-w{max-width:1120px;margin:0 auto;padding:0 18px}.cr-hero{padding:34px 0 18px}.cr-kick{letter-spacing:.14em;text-transform:uppercase;font-size:.78rem;font-weight:800;opacity:.75}'
       '.cr-lead{font-size:1.08rem;line-height:1.65;max-width:820px}.cr-cta{display:inline-block;margin:10px 10px 0 0;padding:12px 20px;border-radius:10px;font-weight:700;text-decoration:none;background:#c9a24a;color:#111}'
       '.cr-cta.alt{background:transparent;border:2px solid currentColor;color:inherit}.cr-price{display:inline-block;margin:14px 0 4px;padding:10px 16px;border-radius:12px;background:rgba(201,162,74,.14);font-weight:800;font-size:1.15rem}'
       '.cr-sec{padding:18px 0;border-top:1px solid rgba(127,127,127,.18)}.cr-tbl{border-collapse:collapse;width:100%;max-width:620px}.cr-tbl th,.cr-tbl td{text-align:left;padding:9px 10px;border-bottom:1px solid rgba(127,127,127,.22)}'
       '.cr-note{font-size:.9rem;opacity:.8}.cr-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px 18px;list-style:none;padding:0}.cr-grid a{display:block;padding:7px 0;text-decoration:none;border-bottom:1px dashed rgba(127,127,127,.3)}'
       '.cr-pills{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}.cr-pills li{border:1px solid rgba(127,127,127,.35);border-radius:999px;padding:5px 12px}'
       '.cr-faq details{border:1px solid rgba(127,127,127,.25);border-radius:10px;padding:12px 16px;margin:8px 0}.cr-faq summary{font-weight:700;cursor:pointer}.cr-crumb{font-size:.9rem;opacity:.8}.cr-crumb a{text-decoration:none}</style>')
TERM = [('/ocean-cruise-terminal-southampton.html', 'Ocean Cruise Terminal'), ('/mayflower-cruise-terminal-southampton.html', 'Mayflower Cruise Terminal'),
        ('/city-cruise-terminal-southampton.html', 'City Cruise Terminal'), ('/horizon-cruise-terminal-southampton.html', 'Horizon Cruise Terminal'),
        ('/qeii-cruise-terminal-southampton.html', 'QEII Cruise Terminal'), ('/southampton-cruise-terminals.html', 'All Southampton terminals')]
def live(p): return os.path.isfile(ROOT + (p + 'index.html' if p.endswith('/') else p))

pages, skipped = [], []
for t in towns:
    if t not in RT or t not in FARES or 'Saloon' not in FARES[t]:
        skipped.append(t); continue
    c, d, rt, fa = CITY[t], CR[t], RT[t], FARES[t]
    name = c['name']; path = '/%s-to-southampton-cruise-terminal.html' % t
    sal = fa['Saloon'][0]; mi = int(round(rt['mi']))
    via = (' The usual route follows the %s.' % roadlist(rt['roads'])) if rt['roads'] else ''
    title = '%s to Southampton Cruise Terminal | From \u00a3%d | Woodford Chauffeur Cars' % (name, sal)
    if len(title) > 75: title = '%s to Southampton Cruise Terminal | From \u00a3%d' % (name, sal)
    desc = 'Fixed-price chauffeur from %s to Southampton cruise terminals: about %d miles by road, saloon from \u00a3%d. Pre-booked, door to door.' % (name, mi, sal)
    book = '/booking/#pu=%s&do=%s' % (urllib.parse.quote_plus(name + ', UK'), urllib.parse.quote_plus('Southampton Cruise Terminal, UK'))
    rows = ''.join('<tr><td>%s</td><td>\u00a3%d</td><td>\u00a3%d</td></tr>' % (E(v), fa[v][0], fa[v][1]) for v in VEH if v in fa)
    more = [p for p in ('/cities/%s/' % t, '/%s-to-heathrow-taxi.html' % t, '/%s-to-gatwick-taxi.html' % t, '/routes-to-southampton-cruise-terminal.html', '/southampton-cruise-transfer-prices.html', '/cruise-connection.html') if live(p)]
    labels = {'/routes-to-southampton-cruise-terminal.html': 'Every route to Southampton cruise terminals', '/southampton-cruise-transfer-prices.html': 'Southampton cruise transfer prices',
              '/cruise-connection.html': 'Heathrow to your ship', '/cities/%s/' % t: '%s city page' % name, '/%s-to-heathrow-taxi.html' % t: '%s to Heathrow' % name, '/%s-to-gatwick-taxi.html' % t: '%s to Gatwick' % name}
    faq = list(d['faq'][:2]) + [{'q': 'Is the price fixed?', 'a': 'Yes. The fares above are our standard fixed prices for this journey, worked out by the same fare engine as our booking page. Peak-time or holiday surcharges, if any apply to your date, are shown before you confirm.'}]
    m = [CSS, '<div class="cr-w"><p class="cr-crumb"><a href="/">Home</a> › <a href="/routes-to-southampton-cruise-terminal.html">Southampton cruise routes</a> › %s</p>' % E(name),
         '<div class="cr-hero"><p class="cr-kick">Cruise transfer · %s</p><h1>%s to Southampton Cruise Terminal</h1>' % (E(c['county'] if c['county'] != 'Region' else 'South East'), E(name)),
         '<p class="cr-lead">A pre-booked, fixed-price chauffeur from your door in %s to your ship at Southampton, about %d miles by road.%s %s</p>' % (E(name), mi, E(via), E(c['exec'].split('. ')[0].rstrip('.') + '.')),
         '<p class="cr-price">Saloon from \u00a3%d one way</p><div><a class="cr-cta" href="%s">Book this transfer</a><a class="cr-cta alt" href="/enquiry.html">Ask for a quote</a></div></div>' % (sal, E(book)),
         '<section class="cr-sec"><h2>Fixed fares from %s</h2><table class="cr-tbl"><thead><tr><th>Vehicle</th><th>One way</th><th>Return</th></tr></thead><tbody>%s</tbody></table><p class="cr-note">Standard fares from our booking engine for a pickup in %s. Your exact price for your address and date is confirmed before you pay.</p></section>' % (E(name), rows, E(name)),
         '<section class="cr-sec"><h2>Embarkation day from %s</h2><p>%s</p><p><strong>Local tip:</strong> %s</p></section>' % (E(name), E(neutral(d['embark'], 'Have luggage packed and travel documents to hand the night before, and allow a generous margin before your check-in window. Some guests prefer to travel the day before and stay near Southampton.')), E(c['tip'])),
         '<section class="cr-sec"><h2>Coming home from the ship</h2><p>%s</p></section>' % E(neutral(d['back'], 'Your chauffeur meets you at the terminal on disembarkation day and drives you home to %s.' % name)),
         '<section class="cr-sec"><h2>Pickup areas around %s</h2><ul class="cr-pills">%s</ul></section>' % (E(name), ''.join('<li>%s</li>' % E(a) for a in c['areas'])),
         '<section class="cr-sec"><h2>Which Southampton terminal?</h2><p>Your ship\u2019s terminal is set by the port for each sailing. We confirm it with you when you book.</p><ul class="cr-grid">%s</ul></section>' % ''.join('<li><a href="%s">%s</a></li>' % (p, E(l)) for p, l in TERM if live(p)),
         '<section class="cr-sec cr-faq"><h2>%s to Southampton: questions</h2>%s</section>' % (E(name), ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(f['q']), E(neutral(f['a']))) for f in faq)),
         '<section class="cr-sec"><h2>More from %s</h2><ul class="cr-grid">%s</ul></section></div>' % (E(name), ''.join('<li><a href="%s">%s</a></li>' % (p, E(labels[p])) for p in more))]
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": HOST + "/"},
            {"@type": "ListItem", "position": 2, "name": "Southampton cruise routes", "item": HOST + "/routes-to-southampton-cruise-terminal.html"},
            {"@type": "ListItem", "position": 3, "name": "%s to Southampton Cruise Terminal" % name, "item": HOST + path}]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f['q'], "acceptedAnswer": {"@type": "Answer", "text": neutral(f['a'])}} for f in faq]},
          {"@context": "https://schema.org", "@type": "Service", "name": "%s to Southampton Cruise Terminal chauffeur transfer" % name, "serviceType": "Cruise transfer",
           "provider": {"@type": "LocalBusiness", "name": "Woodford Chauffeur Cars", "url": HOST + "/"}, "areaServed": name,
           "offers": {"@type": "Offer", "price": sal, "priceCurrency": "GBP", "description": "Saloon, one way, standard fixed fare"}}]
    pages.append((path, build(path, title, desc, ''.join(m), ld), t, sal, mi, rt['roads']))

print('towns', len(towns), 'pages', len(pages), 'skipped', skipped)
for p, _, t, sal, mi, rs in pages[:6] + pages[-3:]:
    print(' ', p, '| %d mi | from GBP %d |' % (mi, sal), roadlist(rs) if rs else '-')
if not APPLY:
    open(BK + '/sample.html', 'w').write(pages[0][1]); print('dry run; sample', BK + '/sample.html'); sys.exit()

ts = time.strftime('%Y%m%d-%H%M%S')
SM = ROOT + '/sitemap.xml'; DIR = ROOT + '/routes-to-southampton-cruise-terminal.html'
subprocess.run(['tar', 'czf', BK + '/before-%s.tgz' % ts, '-P', SM, DIR], check=True)
for p, h, *_ in pages:
    f = ROOT + p
    open(f, 'w', encoding='utf-8').write(h); shutil.chown(f, 'www-data', 'www-data')
s = open(SM, encoding='utf-8').read()
add = ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (HOST, p, time.strftime('%Y-%m-%d')) for p, *_ in pages if '<loc>%s%s</loc>' % (HOST, p) not in s)
st = os.stat(SM); open(SM, 'w', encoding='utf-8').write(s.replace('</urlset>', add + '</urlset>')); os.chown(SM, st.st_uid, st.st_gid)
s = open(DIR, encoding='utf-8').read(); k = s.rfind('</ul>', 0, s.index('</main>'))
li = ''.join('<li><a href="%s">%s to Southampton Cruise Terminal</a></li>' % (p, E(CITY[t]['name'])) for p, _, t, *_ in pages if 'href="%s"' % p not in s)
st = os.stat(DIR); open(DIR, 'w', encoding='utf-8').write(s[:k] + li + s[k:]); os.chown(DIR, st.st_uid, st.st_gid)
print('written', len(pages), '| sitemap +%d | directory +%d links | backup %s/before-%s.tgz' % (add.count('<url>'), li.count('<li>'), BK, ts))
