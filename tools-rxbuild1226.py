#!/usr/bin/env python3
# tools-rxbuild1226.py - rebuild rushxo.co.uk "crawled - currently not indexed" URLs as
# real pages and stop the generic redirects, using the live v2 template as the shell.
#
# Phases (run on the VPS):
#   --geo    : geocode places via Nominatim (1 req/s) + postcodes.io reverse -> geo cache
#   --fares  : price routes through the site's own quote engine -> fares cache
#   (default): dry run build; --apply writes pages + serving fixes
# Serving fix per built/kept URL: append to /etc/apache2/rushxo-couk/restored-pages.map
# (rxkeep layer serves the file early) and REMOVE the URL from rescue-301.map; both
# backed up first. Twins get a 301 to their exact twin via rescue-301.map instead.
# Sitemap: writes sitemap-1226.xml with every URL that now serves 200.
import json, os, re, sys, time, glob, shutil, hashlib, subprocess, html, urllib.request, urllib.parse

RX = '/var/www/rushxo.co.uk'
HERE = os.path.dirname(os.path.abspath(__file__))
BK = '/root/px/rxbuild1226'
APPLY = '--apply' in sys.argv
os.makedirs(BK, exist_ok=True)
GEO = os.path.join(BK, 'geo.json'); FARES = os.path.join(BK, 'fares.json')
MAPDIR = '/etc/apache2/rushxo-couk'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; RushxoPages/1.0; +https://rushxo.co.uk)'}

def jload(p, d=None):
    try: return json.load(open(p))
    except Exception: return {} if d is None else d
def jsave(p, o): json.dump(o, open(p, 'w'))
def fetch(url, data=None, hdr=None, t=25):
    req = urllib.request.Request(url, data=data, headers={**UA, **(hdr or {})})
    return urllib.request.urlopen(req, timeout=t).read().decode('utf-8', 'replace')

URLS = [u for u in jload(os.path.join(HERE, 'urls.json'), []) ]
COPYD = jload(os.path.join(HERE, 'places.json'))

AIR = [('heathrow-airport-lhr','heathrow'),('heathrow-lhr','heathrow'),('heathrow-airport-tw6','heathrow'),('heathrow-airport','heathrow'),
('gatwick-airport-rh6','gatwick'),('gatwick-airport-station','gatwick'),('gatwick-airport','gatwick'),('luton-airport-ltn','luton-airport'),
('stansted-airport-stn','stansted-airport'),('london-city-airport','london-city-airport'),
('southampton-city-cruise-terminal','southampton-cruise-terminal'),('southampton-ocean-terminal','southampton-cruise-terminal'),
('southampton-mayflower-terminal','southampton-cruise-terminal'),('southampton-cruise-port','southampton-cruise-terminal')]
DESTNAME = {'heathrow':'Heathrow Airport','gatwick':'Gatwick Airport','luton-airport':'Luton Airport','stansted-airport':'Stansted Airport',
'london-city-airport':'London City Airport','stansted':'Stansted Airport','luton':'Luton'}
def canon_place(s):
    for a, b in AIR: s = s.replace(a, b)
    s = re.sub(r'-(taxi|transfers?)$', '', s)
    return s
def pretty(s):
    s = re.sub(r'-(?!t\d)([a-z]{1,2}\d{1,2}[a-z]?)$', lambda m: ' ' + m[1].upper(), s)
    w = s.replace('-', ' ').title()
    w = re.sub(r'\b([A-Z][a-z]?\d{1,2}[A-Za-z]?)$', lambda m: m[1].upper(), w)
    for a, b in [('Lhr',''),(' To ',' to '),('Kings Cross','King\u2019s Cross'),('Lords','Lord\u2019s'),('St Jamess','St James\u2019s'),('Upon','upon'),('And','and'),('Of','of')]:
        w = w.replace(a, b)
    return re.sub(r'\s+', ' ', w).strip()

def classify(u):
    if not u.endswith('.html') or '/' in u[1:]: return None
    s = u[1:-5]
    for pre in ('taxi-from-', 'routes-from-'):
        if s.startswith(pre): return ('area', canon_place(s[len(pre):]), None, s)
    if '-to-' in s:
        a, b = canon_place(s).split('-to-', 1)
        return ('route', a, b, s)
    return None

def live_slugs():
    return {os.path.basename(p)[:-5] for p in glob.glob(RX + '/*.html')}

def twin_of(slug, live):
    base = canon_place(slug)
    cand = {base, base + '-taxi', base + '-transfer', base + '-transfers'}
    for c in cand:
        if c != slug and c in live: return c
    return None

# ---------------- geo + fares ----------------
def phase_geo():
    geo = jload(GEO)
    need = set()
    for u in URLS:
        c = classify(u)
        if not c: continue
        for p in (c[1], c[2]):
            if p and p not in geo: need.add(p)
    print('geocoding', len(need))
    for i, p in enumerate(sorted(need)):
        q = pretty(p) + (', London, UK' if len(p) < 18 and '-' not in p else ', UK')
        try:
            j = json.loads(fetch('https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=gb&q=' + urllib.parse.quote(pretty(p) + ', UK')))
            if j:
                lat, lon = float(j[0]['lat']), float(j[0]['lon'])
                pc = ''
                try:
                    r = json.loads(fetch('https://api.postcodes.io/postcodes?lon=%f&lat=%f&limit=1' % (lon, lat)))
                    if r.get('result'): pc = r['result'][0]['postcode']
                except Exception: pass
                geo[p] = {'lat': lat, 'lon': lon, 'pc': pc, 'name': j[0].get('display_name', '')[:90]}
            else: geo[p] = {}
        except Exception as e:
            print('geo fail', p, e); geo[p] = geo.get(p, {})
        if i % 20 == 0: jsave(GEO, geo); print(i, p, geo[p].get('pc', '-'))
        time.sleep(1.05)
    jsave(GEO, geo); print('geo done', len(geo))

def osrm(a, b):
    u = 'https://router.project-osrm.org/route/v1/driving/%f,%f;%f,%f?overview=false' % (a['lon'], a['lat'], b['lon'], b['lat'])
    j = json.loads(fetch(u))
    r = j['routes'][0]
    return r['distance'] / 1609.34, r['duration'] / 60 * 1.15

def phase_fares():
    geo = jload(GEO); fares = jload(FARES)
    routes = [c for c in map(classify, URLS) if c and c[0] == 'route']
    for i, (_, a, b, slug) in enumerate(routes):
        if slug in fares and (fares[slug].get('q') or not (geo.get(a) or {}).get('pc')): continue
        ent0 = fares.get(slug) or {}
        ga, gb = geo.get(a) or {}, geo.get(b) or {}
        ent = dict(ent0) if 'ent0' in dir() else {}
        ent = dict(fares.get(slug) or {})
        if not ent.get('mi') and ga.get('lat') and gb.get('lat'):
            try: mi, mins = osrm(ga, gb); ent['mi'] = round(mi, 1); ent['min'] = int(mins)
            except Exception as e: print('osrm fail', slug, e)
        if ga.get('pc'):
            dest = DESTNAME.get(b)
            dq = dest or (gb.get('pc') or pretty(b))
            try:
                r = json.loads(fetch('https://rushxo.co.uk/quote/quote.php', data=json.dumps({'postcode': ga['pc'], 'destination': dq}).encode(), hdr={'Content-Type': 'application/json'}))
                if r.get('fares'):
                    ent['q'] = r
            except Exception as e: print('quote fail', slug, str(e)[:60])
        fares[slug] = ent
        if i % 15 == 0: jsave(FARES, fares); print(i, slug, list(ent))
        time.sleep(0.4)
    jsave(FARES, fares); print('fares done', len(fares))

# ---------------- page build ----------------
TPL = None
def template():
    global TPL
    if TPL: return TPL
    for cand in ('bath-to-heathrow-taxi.html', 'oxford-to-heathrow-taxi.html', 'bristol-to-heathrow-taxi.html'):
        p = os.path.join(RX, cand)
        if os.path.exists(p):
            s = open(p, encoding='utf-8', errors='replace').read()
            m = re.search(r'(?s)^(.*?)<main\b[^>]*>.*</main>(.*)$', s)
            if m: TPL = (m[1], m[2], cand); return TPL
    raise SystemExit('no template page found')

def hd(seed, lst): return lst[hval(seed) % len(lst)]
def hval(s): return int(hashlib.md5(s.encode()).hexdigest(), 16)
def esc(s): return html.escape(str(s), quote=True)

def head_swap(head, title, desc, slug):
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % esc(title), head, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + esc(desc), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', r'\g<1>https://rushxo.co.uk/%s.html' % slug, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>' + esc(title), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + esc(desc), head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', r'\g<1>https://rushxo.co.uk/%s.html' % slug, head)
    head = re.sub(r'(?s)<script type="application/ld\+json">.*?</script>', '', head)
    return head

def faq_jsonld(faqs):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in faqs]}) + '</script>'

def sec(cls, inner): return '<section class="s%s"><div class="wrap">%s</div></section>' % (cls, inner)

def rel_links(slug, a, b, live):
    outs = []
    pa = re.escape(a.split('-')[0])
    for s in sorted(live):
        if s == slug or '-to-' not in s: continue
        if s.startswith(a + '-to-') or (b and ('-to-' + b in s or s.startswith(b + '-to-'))):
            outs.append(s)
        if len(outs) >= 8: break
    return outs

def fare_rows(q):
    rows = []
    for v in (q.get('fares') or []):
        if isinstance(v, dict) and v.get('vehicle') and v.get('fare'):
            rows.append((v['vehicle'], v.get('capacity',''), int(round(float(v['fare'])))))
    return rows

def build_route(slug, a, b, geo, fares, live):
    A, B = pretty(a), DESTNAME.get(b, pretty(b))
    ca, cb = COPYD.get(a) or {}, COPYD.get(b) or {}
    f = fares.get(slug) or {}
    mi, mins = f.get('mi'), f.get('min')
    rows = fare_rows(f.get('q') or {})
    title = '%s to %s Taxi | Fixed Fare Private Transfer' % (A, B)
    if rows: title = '%s to %s Taxi | Fixed Price from \u00a3%s' % (A, B, int(float(min(float(r[2]) for r in rows))))
    desc = ('Pre-book a fixed-fare private transfer from %s to %s. Professional drivers, %s24/7 pickups and the price agreed before you travel.' % (A, B, 'flight tracking, ' if ('airport' in b or b in ('heathrow','gatwick')) else ''))[:158]
    dist = (' about %s miles and around %d minutes in typical traffic.' % (mi, mins)) if mi else ' with the fare agreed before you travel.'
    hero = '''<div class="hero"><div class="wrap"><nav class="bc1226" style="font-size:.85rem;margin:0 0 10px"><a href="/" style="color:inherit">Home</a> \u203a <a href="/all-routes.html" style="color:inherit">All routes</a> \u203a %s to %s</nav>
<p style="letter-spacing:.14em;text-transform:uppercase;font-size:.8rem;font-weight:800">%s \u2192 %s%s</p>
<h1>Private Transfers from %s to %s %s</h1>
<p>Pre-book a fixed-price private transfer from %s to %s \u2014%s Your fare is per vehicle, not per person, with no meter and no surge. Your driver collects you from the exact address you give us%s.</p>
<p><a class="btn" href="/rushxo-booking.html" style="display:inline-block;background:#F5C518;color:#0b1026;font-weight:800;padding:13px 26px;border-radius:8px;text-decoration:none">Get a fixed fare</a></p></div></div>''' % (
        esc(A), esc(B), esc(A), esc(B), (' \u00b7 %s MILES' % mi) if mi else '', esc(A), esc(B),
        ('\u2014 Fixed Fare from \u00a3%d' % int(float(min(float(r[2]) for r in rows)))) if rows else '\u2014 Fixed Fare, Agreed Before You Travel',
        esc(A), esc(B), dist, (', and tracks your flight' if 'airport' in b or b in ('heathrow','gatwick') else ''))
    parts = [hero]
    if rows:
        tr = ''.join('<tr><td>%s</td><td>%s</td><td>\u00a3%s</td></tr>' % (esc(n), esc(c), esc(p)) for n, c, p in rows)
        parts.append(sec('', '<h2>Fixed fares from %s to %s</h2><p>Every price is for the whole vehicle, one way. The exact total for your date and time is locked when you book.</p><table class="pricing-table" style="width:100%%;border-collapse:collapse"><thead><tr><th style="text-align:left">Vehicle</th><th style="text-align:left">Capacity</th><th style="text-align:left">Fixed price from</th></tr></thead><tbody>%s</tbody></table>' % (esc(A), esc(B), tr)))
    else:
        parts.append(sec('', '<h2>One fixed fare, agreed before you travel</h2><p>Fares from %s to %s are quoted per vehicle for the one-way journey. Enter your exact pickup address in the booking form, or message us on WhatsApp, and the total you see is the total you pay \u2014 waiting time, tolls and card fees included.</p>' % (esc(A), esc(B))))
    jl = []
    if mi: jl.append('The drive is about %s miles and typically takes around %d minutes; we plan airport runs from your check-in deadline, not the average.' % (mi, mins))
    if ca.get('blurb'): parts.append(sec(' alt', '<h2>Leaving %s</h2><p>%s</p><p><em>Driver\u2019s note:</em> %s</p>' % (esc(A), esc(ca['blurb']), esc(ca.get('tip','')))))
    if cb.get('blurb'): parts.append(sec('', '<h2>Arriving at %s</h2><p>%s</p><p><em>Driver\u2019s note:</em> %s</p>' % (esc(B), esc(cb['blurb']), esc(cb.get('tip','')))))
    plan = hd(slug, ['Weekday rush hours are the slow stretch on this run, so for fixed deadlines we suggest the earlier pick-up our team recommends when you book.',
        'Early-morning departures usually beat the traffic; late evening is the quietest window on this route.',
        'If your plans are flexible, mid-morning or after 7pm usually gives the smoothest run.'])
    parts.append(sec(' alt', '<h2>Planning the journey</h2><p>%s%s</p><p>Book the return at the same time and each leg keeps its own fixed fare%s.</p>' % (
        (jl[0] + ' ') if jl else '', plan, ('; for arrivals your driver meets you with a name board' if ('airport' in b or b in ('heathrow','gatwick')) else ''))))
    faqs = [
        ('How much is a taxi from %s to %s?' % (A, B),
         ('Fixed fares start at \u00a3%d for a saloon; the exact total for your date and time shows before you confirm.' % int(float(min(float(r[2]) for r in rows)))) if rows else 'You get a fixed per-vehicle quote before you book, and it does not change on the day.'),
        (hd(slug + '1', ['Is the price fixed?', 'Will the fare change on the day?']), 'Yes \u2014 the fare is locked when you book. No meter, no surge, and waiting time, tolls and card fees are included.'),
        ('How long does %s to %s take?' % (A, B), ('About %d minutes in typical traffic over roughly %s miles.' % (mins, mi)) if mi else 'Journey time depends on traffic on the day; your driver plans the quickest route with live traffic.'),
        (hd(slug + '2', ['Can I book a return?', 'Do you do round trips?']), 'Yes. Book both directions together and each leg has its own fixed fare.'),
        ('Do you provide child seats?', 'Yes, on request \u2014 add the number and ages of children when you book.')]
    fh = ''.join('<details class="faq-item"><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(aa)) for q, aa in faqs)
    parts.append(sec('', '<h2>%s to %s taxi FAQs</h2>%s' % (esc(A), esc(B), fh)) + faq_jsonld(faqs))
    rl = rel_links(slug, a, b, live)
    if rl:
        parts.append(sec(' alt', '<h2>Related journeys</h2><ul>%s</ul>' % ''.join('<li><a href="/%s.html">%s</a></li>' % (s, esc(pretty(re.sub(r'-(taxi|transfers?)$','',s)).replace(' To ',' to '))) for s in rl)))
    parts.append(sec(' dark', '<h2>Book your %s to %s transfer</h2><p>Fares are per vehicle with everything included. Enter your pickup and destination to see your fixed fare \u2014 no account needed.</p><p><a class="btn" href="/rushxo-booking.html" style="display:inline-block;background:#F5C518;color:#0b1026;font-weight:800;padding:13px 26px;border-radius:8px;text-decoration:none">Book now \u2192</a></p>' % (esc(A), esc(B))))
    return title, desc, '<main>' + ''.join(parts) + '</main>'

def build_area(slug, a, live):
    A = pretty(a); ca = COPYD.get(a) or {}
    kind = 'taxi-from' if slug.startswith('taxi-from') else 'routes-from'
    title = ('Taxi from %s | Fixed-Fare Private Hire' if kind == 'taxi-from' else 'Routes from %s | Fixed-Fare Transfers') % A
    desc = ('Pre-book a fixed-fare private taxi from %s to any UK airport, cruise terminal, station or address. Price agreed before you travel, 24/7.' % A)[:158]
    outs = [s for s in sorted(live) if s.startswith(canon_place(a) + '-to-')][:10]
    dests = ['Heathrow Airport', 'Gatwick Airport', 'Stansted Airport', 'Luton Airport', 'London City Airport', 'Southampton Cruise Terminal']
    hero = '<div class="hero"><div class="wrap"><h1>Taxi from %s \u2014 Fixed Fares, Pre-Booked</h1><p>Door-to-door private hire from %s to airports, cruise terminals, stations and events across the UK. The fare is agreed per vehicle before you travel.</p><p><a class="btn" href="/rushxo-booking.html" style="display:inline-block;background:#F5C518;color:#0b1026;font-weight:800;padding:13px 26px;border-radius:8px;text-decoration:none">Get a fixed fare</a></p></div></div>' % (esc(A), esc(A))
    parts = [hero]
    if ca.get('blurb'): parts.append(sec('', '<h2>About pickups in %s</h2><p>%s</p><p><em>Driver\u2019s note:</em> %s</p>' % (esc(A), esc(ca['blurb']), esc(ca.get('tip','')))))
    parts.append(sec(' alt', '<h2>Where we take you from %s</h2><ul>%s</ul>' % (esc(A), ''.join('<li>%s \u2014 fixed fare quoted at booking</li>' % d for d in dests))))
    if outs: parts.append(sec('', '<h2>Popular routes from %s</h2><ul>%s</ul>' % (esc(A), ''.join('<li><a href="/%s.html">%s</a></li>' % (s, esc(pretty(re.sub(r'-(taxi|transfers?)$','',s)).replace(' To ',' to '))) for s in outs))))
    faqs = [('How do I book a taxi from %s?' % A, 'Enter your pickup address and destination in the booking form; your fixed fare shows before you confirm. Or message us on WhatsApp.'),
            ('Are fares from %s fixed?' % A, 'Yes \u2014 per vehicle, agreed at booking, with waiting time, tolls and card fees included.'),
            ('Do you cover early and late pickups?', 'Yes, we operate 24/7 including bank holidays; early airport runs are our bread and butter.')]
    parts.append(sec(' alt', '<h2>FAQs</h2>%s' % ''.join('<details class="faq-item"><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(aa)) for q, aa in faqs)) + faq_jsonld(faqs))
    parts.append(sec(' dark', '<h2>Book your %s pickup</h2><p><a class="btn" href="/rushxo-booking.html" style="display:inline-block;background:#F5C518;color:#0b1026;font-weight:800;padding:13px 26px;border-radius:8px;text-decoration:none">Book now \u2192</a></p>' % esc(A)))
    return title, desc, '<main>' + ''.join(parts) + '</main>'

def main():
    geo, fares = jload(GEO), jload(FARES)
    live = live_slugs()
    head, tail, tname = template()
    print('template:', tname, '| live pages:', len(live))
    built, kept, twins, left = [], [], [], []
    for u in URLS:
        c = classify(u)
        s = u[1:-5] if u.endswith('.html') and '/' not in u[1:] else None
        if s and s in live:
            kept.append(s); continue
        if s:
            t = twin_of(s, live)
            if t: twins.append((s, t)); continue
        if not c: 
            if u not in ('/sitemap.xml',): left.append(u)
            continue
        kind, a, b, slug = c
        if kind == 'route' and (a not in COPYD and b not in COPYD and not (fares.get(slug) or {}).get('mi')):
            left.append(u); continue
        title, desc, mainhtml = (build_route(slug, a, b, geo, fares, live) if kind == 'route' else build_area(slug, a, live))
        page = head_swap(head, title, desc, slug) + mainhtml + tail
        built.append(slug)
        if APPLY:
            p = os.path.join(RX, slug + '.html')
            open(p, 'w', encoding='utf-8').write(page)
            shutil.chown(p, 'www-data', 'www-data')
        elif len(built) <= 3:
            open(os.path.join(BK, 'sample-' + slug + '.html'), 'w').write(page)
    print('built=%d kept=%d twins=%d left=%d' % (len(built), len(kept), len(twins), len(left)))
    json.dump({'built': built, 'kept': kept, 'twins': twins, 'left': left}, open(os.path.join(BK, 'plan.json'), 'w'), indent=1)
    if not APPLY:
        print('samples in', BK); return
    # serving fixes
    ts = time.strftime('%Y%m%d-%H%M')
    for mp in ('restored-pages.map', 'rescue-301.map'):
        shutil.copy2(os.path.join(MAPDIR, mp), os.path.join(BK, mp + '.bak-' + ts))
    keep = sorted(set(built) | set(kept))
    rp = open(os.path.join(MAPDIR, 'restored-pages.map')).read()
    add = [('/%s.html 1' % s) for s in keep if ('/%s.html' % s) not in rp]
    open(os.path.join(MAPDIR, 'restored-pages.map'), 'a').write('\n# rxbuild1226\n' + '\n'.join(add) + '\n')
    resc = open(os.path.join(MAPDIR, 'rescue-301.map')).read().splitlines()
    keepset = {'/%s.html' % s for s in keep}
    out = [l for l in resc if l.split(' ')[0] not in keepset]
    for s, t in twins: out.append('/%s.html https://rushxo.co.uk/%s.html' % (s, t))
    open(os.path.join(MAPDIR, 'rescue-301.map'), 'w').write('\n'.join(out) + '\n')
    print('maps updated: +%d keep, %d rescue lines (was %d), +%d twin redirects' % (len(add), len(out), len(resc), len(twins)))
    # sitemap
    urls = ''.join('<url><loc>https://rushxo.co.uk/%s.html</loc><lastmod>%s</lastmod></url>' % (s, time.strftime('%Y-%m-%d')) for s in keep)
    open(os.path.join(RX, 'sitemap-1226.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % urls)
    shutil.chown(os.path.join(RX, 'sitemap-1226.xml'), 'www-data', 'www-data')
    print('sitemap-1226.xml written with', len(keep), 'urls')

if __name__ == '__main__':
    if '--geo' in sys.argv: phase_geo()
    elif '--fares' in sys.argv: phase_fares()
    else: main()
