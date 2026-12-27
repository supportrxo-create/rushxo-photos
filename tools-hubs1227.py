#!/usr/bin/env python3
"""hubs1227: route hubs on every transfer site, built from that site's own route pages.
  /hubs/                         index of all hubs
  /hubs/southampton-cruise/      every route to/from the Southampton cruise terminals, by county
  /hubs/cruise-ports/<port>/     other cruise and ferry ports
  /hubs/london-airports/<apt>/   Heathrow, Gatwick, Stansted, Luton, London City, Southend (+ other airports)
  /hubs/london-stations/<stn>/   London termini
  /hubs/london/                  London areas by sub-region (+ hotels)
  /hubs/cities/                  towns and cities by county
  /hubs/events-london/ , /hubs/events-outside-london/ , /hubs/events/<venue>/
  /counties/<county>/            every place and route in a county
  /cities/<town>/                per town (only where the site has no hub for it yet), with the town's DeepSeek profile
Uses the site's own page as the shell (header/footer), links only to the site's own pages, no prices, no phone numbers.
Usage: python3 hubs1227.py --site=glt|hlt|lt247|ltt|gat|totg|wfc|ban [--apply]
Manifest/backups: /root/px/hubs1227/<site>/
"""
import os, re, sys, json, shutil, html as H, collections
from urllib.parse import urlparse
ARGS = dict(a[2:].split('=', 1) if '=' in a else (a[2:], '1') for a in sys.argv[1:] if a.startswith('--'))
SITE = ARGS['site']; APPLY = 'apply' in ARGS
CFG = {'glt': ('/docker/getlondontransfer/html', 'https://getlondontransfer.co.uk', 'cities/winchester/index.html'),
       'hlt': ('/docker/heathrowlicensedtaxis/html', 'https://heathrowlicensedtaxis.co.uk', 'taxis-from-fulham/index.html'),
       'lt247': ('/docker/lutontaxi247/html', 'https://lutontaxi247.com', 'taxis-from-letchworth/index.html'),
       'ltt': ('/docker/lutontaxitransfers/html', 'https://lutontaxitransfers.co.uk', 'taxis-from-letchworth/index.html'),
       'gat': ('/docker/gatwick-airporttaxis/site', 'https://gatwick-airporttaxis.com', 'taxis-from-crawley/index.html'),
       'totg': ('/var/www/taxionthego.co.uk', 'https://taxionthego.co.uk', 'boroughs/enfield/index.html'),
       'wfc': ('/var/www/woodfordchauffeurcars.co.uk', 'https://www.woodfordchauffeurcars.co.uk', 'cities/winchester/index.html'),
       'ban': ('/docker/banburytaxis/site', 'https://banburytaxis.com', None)}
ROOT, DOM, TPL = CFG[SITE]
MARK = '<!--hubs1227-->'; BAK = '/root/px/hubs1227/' + SITE
FOCUS = ['London', 'Kent', 'Surrey', 'East Sussex', 'West Sussex'] if SITE == 'totg' else None
PL = {}; exec(open('/root/px/places1227.py', encoding='utf-8').read(), PL)
info = PL['info']
# place profiles via orig10 helpers
o10 = open('/root/px/orig10.py', encoding='utf-8').read(); sys_argv = sys.argv; sys.argv = ['orig10', '--site=' + ('glt' if SITE in ('totg', 'wfc', 'ban') else SITE)]
NS = {}; exec(o10[:o10.index('def main')], NS); sys.argv = sys_argv
PROF, slugify, clean, BADRX = NS['PROF'], NS['slugify'], NS['clean'], NS['BADRX']
CANON = {'kingston': 'kingston-upon-thames', 'richmond-upon-thames': 'richmond', 'staines': 'staines-upon-thames', 'sunbury': 'sunbury-on-thames', 'ashford': 'ashford-kent',
         'gillingham': 'gillingham-kent', 'tunbridge-wells': 'royal-tunbridge-wells', 'angel': 'angel-islington', 'camden': 'camden-town',
         'hammersmith-fulham': 'hammersmith-and-fulham', 'kensington-chelsea': 'kensington-and-chelsea', 'barking-dagenham': 'barking-and-dagenham', 'london': 'central-london'}
e = H.escape
def sl(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def ekey(slug):
    i = info(slug)
    if i['type'] in ('airport', 'cruise', 'station', 'venue', 'hotel', 'foreign'): return sl(i['name'])
    return CANON.get(slug, slug)
# ---------- routes ----------
IDX = json.load(open('/root/px/routeindex.json'))[SITE]
routes = []; seen = set()
for r in IDX:
    a, b = info(r['os']), info(r['ds'])
    if 'junk' in (a['type'], b['type']): continue
    path = urlparse(r['url']).path
    anchor = '%s to %s' % (a['name'], b['name'])
    if anchor in seen: continue
    seen.add(anchor)
    routes.append({'path': path, 'o': r['os'], 'd': r['ds'], 'a': a, 'b': b, 'ka': ekey(r['os']), 'kb': ekey(r['ds']), 'anchor': anchor})
print(SITE, 'routes usable', len(routes))
if 'unmapped' in ARGS:
    um = collections.Counter(x for r in routes for x, i in ((r['o'], r['a']), (r['d'], r['b'])) if i['county'] == 'Other')
    print('UNMAPPED', ' '.join('%s:%d' % kv for kv in um.most_common())); sys.exit()
# ---------- existing hubs on the site ----------
def exists_url(rel): return os.path.exists(os.path.join(ROOT, rel))
def existing_hub(key):
    for cand in ('cities/%s/index.html', 'taxis-from-%s/index.html', 'taxis-from-%s.html', '%s-area-taxis/index.html', 'boroughs/%s/index.html'):
        rel = cand % key
        if exists_url(rel):
            p = os.path.join(ROOT, rel)
            if MARK in open(p, encoding='utf-8', errors='replace').read(): continue   # our own page
            return '/' + (rel[:-10] if rel.endswith('index.html') else rel)
    return None
# ---------- shell ----------
def load_shell():
    if TPL and exists_url(TPL): return open(os.path.join(ROOT, TPL), encoding='utf-8', errors='replace').read()
    for r in IDX:
        rel = urlparse(r['url']).path.lstrip('/')
        p = os.path.join(ROOT, rel, 'index.html') if (rel.endswith('/') or not rel.endswith('.html')) else os.path.join(ROOT, rel)
        if os.path.isfile(p): return open(p, encoding='utf-8', errors='replace').read()
SHELL = load_shell()
mt = re.search(r'<title>(.*?)</title>', SHELL, re.S)
BRAND = {'glt': 'Get London Transfer', 'hlt': 'Heathrow Licensed Taxis', 'lt247': 'Luton Taxi 247', 'ltt': 'Luton Taxi Transfers', 'gat': 'Gatwick Airport Taxis',
         'totg': 'Taxi On The Go', 'wfc': 'Woodford Chauffeur Cars', 'ban': 'Banbury Taxis'}[SITE]
PADTOP = {'hlt': 120}.get(SITE, 18)
CSS = ('<style id="hb1227">.hb1227{max-width:1120px;margin:0 auto;padding:%dpx 20px 30px}' % PADTOP + '.hb1227 .crumb{font-size:.9rem;opacity:.8;margin:0 0 10px}'
       '.hb1227 .crumb a{text-decoration:none}.hb1227 h1{margin:8px 0 10px}.hb1227 .lead{font-size:1.05rem;line-height:1.6;max-width:860px}'
       '.hb1227 h2{margin:28px 0 10px}.hb1227 h3{margin:18px 0 6px;font-size:1.08rem}.hb1227 ul.grid{list-style:none;padding:0;margin:0;display:grid;'
       'grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:4px 18px}.hb1227 ul.grid li a{display:block;padding:5px 0;text-decoration:none;'
       'border-bottom:1px dashed rgba(127,127,127,.3)}.hb1227 ul.grid li a:hover{text-decoration:underline}.hb1227 details{margin:8px 0;border:1px solid '
       'rgba(127,127,127,.25);border-radius:8px;padding:8px 12px}.hb1227 summary{cursor:pointer;font-weight:700}.hb1227 .jump a{display:inline-block;margin:0 12px 6px 0}'
       '.hb1227 .cnt{opacity:.7;font-weight:400;font-size:.9em}.hb1227 .prof h3{font-size:1.02rem}.hb1227 .prof ul{padding-left:20px}</style>')
UNSAFE = set()
def page(rel_dir, title, desc, crumbs, body, faqs=None):
    t = SHELL
    url = DOM + '/' + rel_dir + ('/' if rel_dir else '')
    t = re.sub(r'<title>.*?</title>', '<title>%s</title>' % e(title), t, count=1, flags=re.S)
    t = re.sub(r'<meta[^>]+name="description"[^>]*>', '', t, flags=re.I)
    t = re.sub(r'<link[^>]+rel="canonical"[^>]*>', '', t, flags=re.I)
    t = re.sub(r'<link[^>]+hreflang=[^>]*>', '', t, flags=re.I)
    t = re.sub(r'<meta[^>]+name="robots"[^>]*>', '', t, flags=re.I)
    t = re.sub(r'<meta[^>]+property="og:(?:title|description|url)"[^>]*>', '', t, flags=re.I)
    t = re.sub(r'<meta[^>]+name="twitter:(?:title|description)"[^>]*>', '', t, flags=re.I)
    t = re.sub(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', '', t, flags=re.S | re.I)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (n, u) in enumerate(crumbs)]}]
    if faqs: ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    head = ('<meta name="description" content="%s"><link rel="canonical" href="%s"><meta name="robots" content="index,follow">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">%s%s') % (
        e(desc), url, e(title), e(desc), url, ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld), CSS)
    t = t.replace('</head>', head + '</head>', 1)
    cr = ' &rsaquo; '.join('<a href="%s">%s</a>' % (u, e(n)) for n, u in crumbs[:-1]) + ' &rsaquo; ' + e(crumbs[-1][0])
    inner = MARK + '<div class="hb1227"><nav class="crumb" aria-label="Breadcrumb">%s</nav>%s</div>' % (cr, body)
    if BADRX.search(re.sub(r'<script.*?</script>', '', inner, flags=re.S)): UNSAFE.add(rel_dir)
    m = re.search(r'<main[^>]*>', t)
    if m:
        end = t.find('</main>', m.end())
        if end < 0: end = t.find('<footer', m.end())
        t = t[:m.end()] + inner + t[end:]
    else:
        f = t.find('<footer'); t = t[:f] + '<main>' + inner + '</main>' + t[f:]
    return rel_dir, t
def links(rs, other):
    rs = sorted(rs, key=lambda r: r['anchor'])
    return '<ul class="grid">%s</ul>' % ''.join('<li><a href="%s">%s</a></li>' % (e(r['path']), e(r['anchor'])) for r in rs)
def county_order(keys):
    keys = list(keys)
    if FOCUS: return [k for k in FOCUS if k in keys] + sorted(k for k in keys if k not in FOCUS)
    return (['London'] if 'London' in keys else []) + sorted(k for k in keys if k != 'London')
def grouped_by_county(rs, side_info, open_first=False):
    """rs: routes; side_info(r) -> info of the OTHER end"""
    g = collections.defaultdict(list)
    for r in rs:
        i = side_info(r); c = i['county']
        if c == 'London airports': c = 'Airports'
        if c == 'London' and i.get('sub'): c = 'London: ' + i['sub']
        g[c].append(r)
    def ck(c): return c.split(':')[0]
    order = []
    for top in county_order(set(ck(c) for c in g)):
        subs = sorted(c for c in g if ck(c) == top)
        if FOCUS and top == 'London': subs.sort(key=lambda c: (0 if 'South East' in c else 1, c))
        order += subs
    out = []
    for n, c in enumerate(order):
        lab = c
        if FOCUS and ck(c) not in FOCUS and (n == 0 or ck(order[n - 1]) in FOCUS): out.append('<h3>Other areas</h3>')
        out.append('<details%s><summary>%s <span class="cnt">(%d)</span></summary>%s</details>' % (' open' if (open_first and n == 0) or len(order) <= 3 else '', e(lab), len(g[c]), links(g[c], None)))
    return ''.join(out)
# ---------- entity maps ----------
ent = collections.defaultdict(list)      # key -> routes touching it
einfo = {}
for r in routes:
    for k, i, oi in ((r['ka'], r['a'], r['b']), (r['kb'], r['b'], r['a'])):
        ent[k].append((r, oi)); einfo.setdefault(k, i)
def other_info(k):
    return lambda r: r['b'] if r['ka'] == k else r['a']
PAGES = []
HUBS = []   # (title, url, count) for index
def entity_page(base, k, cat_title, cat_url, extra_lead=''):
    i = einfo[k]; rs = [r for r, _ in ent[k]]
    title = 'Taxis to and from %s: every route by county | %s' % (i['name'], BRAND)
    desc = 'All %d %s routes to and from %s, grouped by county and area. Open a route for its fare and booking details.' % (len(rs), BRAND, i['name'])
    body = '<h1>Taxis to and from %s</h1><p class="lead">%d routes on this site start or finish at %s. %sPick a county or London area, then open the route page for its fare and how to book.</p>%s' % (
        e(i['name']), len(rs), e(i['name']), extra_lead, grouped_by_county(rs, other_info(k), True))
    body += '<p><a href="%s">&larr; %s</a> &middot; <a href="/hubs/">All route hubs</a></p>' % (cat_url, e(cat_title))
    PAGES.append(page('%s/%s' % (base, k), title, desc, [('Home', '/'), ('Route hubs', '/hubs/'), (cat_title, cat_url), (i['name'], '/%s/%s/' % (base, k))], body))
    return len(rs)
def cat_page(base, title_h1, cat_title, lead, keys, grouping=None):
    keys = [k for k in keys if ent.get(k)]
    if not keys: return 0
    tot = 0; items = []
    for k in sorted(keys, key=lambda k: (-len(ent[k]), einfo[k]['name'])):
        n = entity_page(base, k, cat_title, '/%s/' % base); tot += n
        items.append((k, n))
    if grouping:
        g = collections.defaultdict(list)
        for k, n in items: g[grouping(einfo[k])].append((k, n))
        sec = ''.join('<h2>%s</h2><ul class="grid">%s</ul>' % (e(c), ''.join('<li><a href="/%s/%s/">%s <span class="cnt">(%d routes)</span></a></li>' % (base, k, e(einfo[k]['name']), n) for k, n in g[c]))
                      for c in county_order(g.keys()) if g[c])
    else:
        sec = '<ul class="grid">%s</ul>' % ''.join('<li><a href="/%s/%s/">%s <span class="cnt">(%d routes)</span></a></li>' % (base, k, e(einfo[k]['name']), n) for k, n in items)
    body = '<h1>%s</h1><p class="lead">%s</p>%s<p><a href="/hubs/">All route hubs</a></p>' % (e(title_h1), lead, sec)
    PAGES.append(page(base, '%s | %s' % (title_h1, BRAND), '%s %d routes, grouped by place and county.' % (title_h1 + '.', tot), [('Home', '/'), ('Route hubs', '/hubs/'), (cat_title, '/%s/' % base)], body))
    HUBS.append((cat_title, '/%s/' % base, tot)); return tot
bytype = collections.defaultdict(set)
for k, i in einfo.items(): bytype[i['type']].add(k)
SOTON = {k for k in bytype['cruise'] if einfo[k]['county'] == 'Hampshire' and 'Southampton' in einfo[k]['name']}
# Southampton cruise: merged single page listing all Southampton terminals
if SOTON:
    rs = []; seen2 = set()
    for k in SOTON:
        for r, _ in ent[k]:
            if r['path'] not in seen2: seen2.add(r['path']); rs.append(r)
    def soi(r): return r['b'] if r['ka'] in SOTON else r['a']
    body = ('<h1>Southampton cruise transfers: every route</h1><p class="lead">%d routes on this site run to or from the Southampton cruise terminals (Ocean, Mayflower/City, QEII and Horizon). '
            'Pick a county or London area, then open the route for its fare and booking details.</p>%s' % (len(rs), grouped_by_county(rs, soi, True)))
    body += '<h2>Terminals</h2><ul class="grid">%s</ul><p><a href="/hubs/">All route hubs</a></p>' % ''.join(
        '<li><a href="/hubs/southampton-cruise/%s/">%s</a></li>' % (k, e(einfo[k]['name'])) for k in sorted(SOTON) if k != 'southampton-cruise-port')
    PAGES.append(page('hubs/southampton-cruise', 'Southampton cruise transfers: every route by county | %s' % BRAND,
                      'All %d Southampton cruise terminal routes, grouped by county and London area.' % len(rs), [('Home', '/'), ('Route hubs', '/hubs/'), ('Southampton cruise', '/hubs/southampton-cruise/')], body))
    for k in SOTON:
        if k != 'southampton-cruise-port': entity_page('hubs/southampton-cruise', k, 'Southampton cruise', '/hubs/southampton-cruise/')
    HUBS.insert(0, ('Southampton cruise', '/hubs/southampton-cruise/', len(rs)))
cat_page('hubs/cruise-ports', 'Cruise and ferry port transfers', 'Cruise ports', 'Every route on this site to and from UK cruise and ferry ports other than Southampton.', bytype['cruise'] - SOTON, lambda i: i['county'])
cat_page('hubs/london-airports', 'London airport transfers', 'London airports', 'Every route on this site to and from the London airports, then other UK and overseas airports.',
         {k for k in bytype['airport'] | bytype['foreign'] if einfo[k]['type'] == 'airport' or 'Paris CDG' in einfo[k]['name'] or 'Orly' in einfo[k]['name']},
         lambda i: 'London airports' if i['county'] == 'London airports' else ('Other UK airports' if i['type'] == 'airport' else 'Overseas airports'))
cat_page('hubs/london-stations', 'London station transfers', 'London stations', 'Every route on this site to and from the London rail termini and other major stations.',
         {k for k in bytype['station'] if einfo[k]['county'] == 'London'})
cat_page('hubs/stations', 'Station transfers outside London', 'Other stations', 'Every route on this site to and from major stations outside London.', {k for k in bytype['station'] if einfo[k]['county'] != 'London'}, lambda i: i['county'])
cat_page('hubs/events-london', 'London event venue transfers', 'Events in London', 'Every route on this site to and from London stadiums, arenas, concert venues and attractions.',
         {k for k in bytype['venue'] if einfo[k]['county'] == 'London'}, lambda i: 'London: ' + (i['sub'] or 'Other'))
cat_page('hubs/events-outside-london', 'Event venue transfers outside London', 'Events outside London', 'Every route on this site to and from stadiums, racecourses, circuits, attractions and country hotels outside London.',
         {k for k in bytype['venue'] if einfo[k]['county'] != 'London'} | {k for k in bytype['hotel'] if einfo[k]['county'] != 'London'}, lambda i: i['county'])
cat_page('hubs/london-hotels', 'London hotel transfers', 'London hotels', 'Every route on this site to and from London hotels.', {k for k in bytype['hotel'] if einfo[k]['county'] == 'London'})
# ---------- city hubs ----------
CITY = {}   # key -> url
created_city = 0
def city_sections(k):
    rs = [r for r, _ in ent[k]]
    def oth(r): return r['b'] if r['ka'] == k else r['a']
    groups = [('Airports', lambda i: i['type'] == 'airport' or (i['type'] == 'foreign' and 'Airport' in i['name'] + 'CDG Orly')),
              ('Cruise ports and ferries', lambda i: i['type'] == 'cruise'), ('Stations', lambda i: i['type'] == 'station'),
              ('Events and venues', lambda i: i['type'] == 'venue'), ('Hotels', lambda i: i['type'] == 'hotel')]
    used = set(); out = []
    for lab, f in groups:
        g = [r for r in rs if f(oth(r))]
        if g: used |= {id(r) for r in g}; out.append('<h2>%s</h2>%s' % (lab, links(g, None)))
    rest = [r for r in rs if id(r) not in used]
    if rest: out.append('<h2>Areas, towns and cities</h2>' + grouped_by_county(rest, oth))
    return rs, ''.join(out)
def prof_html(name, p):
    if not p: return '', []
    ul = lambda xs: '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in xs if isinstance(x, str))
    s = []
    if p.get('overview'): s.append('<h2>About %s</h2>%s' % (e(name), ''.join('<p>%s</p>' % e(p[x]) for x in ('overview', 'history', 'character') if p.get(x))))
    for x, t in (('transport', 'Getting around %s'), ('airport_notes', 'Airport transfers from %s')):
        if p.get(x): s.append('<h2>%s</h2><p>%s</p>' % (t % e(name), e(p[x])))
    for x, t in (('pickups', 'Pickup points in %s'), ('landmarks', 'Popular places in %s'), ('hotels', 'Hotels in %s we serve'), ('local_tips', 'Local tips for %s')):
        if p.get(x): s.append('<h2>%s</h2>%s' % (t % e(name), ul(p[x])))
    for x, t in (('timing', 'Best times to travel from %s'), ('parking', 'Parking and waiting in %s'), ('luggage', 'Luggage and vehicle advice for %s')):
        if p.get(x): s.append('<h2>%s</h2><p>%s</p>' % (t % e(name), e(p[x])))
    faqs = [qa for qa in p.get('faqs', []) if isinstance(qa, list) and len(qa) == 2]
    if faqs: s.append('<h2>Questions about %s</h2>%s' % (e(name), ''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in faqs)))
    blk = '<div class="prof">%s</div>' % ''.join(s)
    if BADRX.search(blk): return '', []
    return blk, faqs
for k in sorted(bytype['place'] | bytype['london']):
    if k not in ent or len(ent[k]) < 3: continue
    ex = existing_hub(k) or (existing_hub(next((s for s, c in CANON.items() if c == k), '')) if k in CANON.values() else None)
    if ex: CITY[k] = ex; continue
    i = einfo[k]; rs, secs = city_sections(k)
    p = clean(PROF.get(slugify(k) or '', {}))
    ph, faqs = prof_html(i['name'], p)
    cty = 'London' if i['county'] == 'London' else i['county']
    body = '<h1>%s taxis and transfers</h1><p class="lead">Every route this site runs to and from %s: %d in all, grouped by where you are going. Open a route for its fare and booking details.</p>%s%s' % (
        e(i['name']), e(i['name']), len(rs), secs, ph)
    body += '<p><a href="/counties/%s/">More in %s</a> &middot; <a href="/hubs/cities/">All towns and cities</a> &middot; <a href="/hubs/">All route hubs</a></p>' % (sl(cty), e(cty))
    PAGES.append(page('cities/%s' % k, '%s Taxis & Transfers: every route | %s' % (i['name'], BRAND),
                      'All %d taxi and transfer routes to and from %s: airports, cruise ports, stations, venues and towns.' % (len(rs), i['name']),
                      [('Home', '/'), ('Route hubs', '/hubs/'), (cty, '/counties/%s/' % sl(cty)), (i['name'], '/cities/%s/' % k)], body, faqs))
    CITY[k] = '/cities/%s/' % k; created_city += 1
# ---------- London + cities directory ----------
def dir_page(base, h1, cat, lead, keys, grp):
    g = collections.defaultdict(list)
    for k in keys:
        if k in CITY: g[grp(einfo[k])].append(k)
    if not g: return
    sec = ''.join('<h2>%s</h2><ul class="grid">%s</ul>' % (e(c), ''.join('<li><a href="%s">%s <span class="cnt">(%d routes)</span></a></li>' % (CITY[k], e(einfo[k]['name']), len(ent[k]))
                                                                        for k in sorted(g[c], key=lambda k: einfo[k]['name']))) for c in county_order(g.keys()))
    n = sum(len(v) for v in g.values())
    PAGES.append(page(base, '%s | %s' % (h1, BRAND), '%s: %d places with their own route pages.' % (h1, n), [('Home', '/'), ('Route hubs', '/hubs/'), (cat, '/%s/' % base)],
                      '<h1>%s</h1><p class="lead">%s</p>%s<p><a href="/hubs/">All route hubs</a></p>' % (e(h1), lead, sec)))
    HUBS.append((cat, '/%s/' % base, n))
def lsub(i):
    s = i['sub'] or 'London'
    return ('0 ' if FOCUS and 'South East' in s else '') + s
dir_page('hubs/london', 'London taxis by area', 'London', 'Every London area we have routes for, grouped by part of London. Each area page lists all of its routes.',
         bytype['london'], lambda i: (i['sub'] or 'London'))
dir_page('hubs/cities', 'Towns and cities by county', 'Towns and cities', 'Every town and city outside London we have routes for, grouped by county.',
         bytype['place'], lambda i: i['county'])
# ---------- county pages ----------
cty_routes = collections.defaultdict(list); cty_keys = collections.defaultdict(set)
for r in routes:
    for k, i in ((r['ka'], r['a']), (r['kb'], r['b'])):
        if i['type'] in ('junk',) or i['county'] in (None, 'London airports'): continue
        cty_routes[i['county']].append((k, r)); cty_keys[i['county']].add(k)
made_cty = []
for c, lst in cty_routes.items():
    if len(lst) < 3: continue
    places = sorted(cty_keys[c], key=lambda k: einfo[k]['name'])
    pl = ''.join('<li><a href="%s">%s <span class="cnt">(%d)</span></a></li>' % (CITY.get(k) or '#r-' + k, e(einfo[k]['name']), len(ent[k])) for k in places)
    by = collections.defaultdict(list)
    for k, r in lst: by[k].append(r)
    det = ''.join('<details id="r-%s"><summary>%s <span class="cnt">(%d)</span></summary>%s</details>' % (k, e(einfo[k]['name']), len(by[k]), links(by[k], None)) for k in places if by[k])
    body = '<h1>Taxis and transfers in %s</h1><p class="lead">%d routes on this site start or finish in %s, across %d places. Open a place for all of its routes.</p><h2>Places in %s</h2><ul class="grid">%s</ul><h2>All routes by place</h2>%s<p><a href="/hubs/">All route hubs</a></p>' % (
        e(c), len(lst), e(c), len(places), e(c), pl, det)
    PAGES.append(page('counties/%s' % sl(c), 'Taxis & Transfers in %s: every route | %s' % (c, BRAND), 'All %d taxi and transfer routes in %s, by town, venue and station.' % (len(lst), c),
                      [('Home', '/'), ('Route hubs', '/hubs/'), (c, '/counties/%s/' % sl(c))], body))
    made_cty.append((c, len(lst)))
# ---------- hubs index ----------
cl = ''.join('<li><a href="/counties/%s/">%s <span class="cnt">(%d routes)</span></a></li>' % (sl(c), e(c), n) for c, n in sorted(made_cty, key=lambda x: (county_order([x[0], 'zzz']).index(x[0]) if FOCUS and x[0] in FOCUS else 99, -x[1])))
hl = ''.join('<li><a href="%s">%s <span class="cnt">(%d)</span></a></li>' % (u, e(t), n) for t, u, n in HUBS)
PAGES.append(page('hubs', 'All route hubs: airports, cruise, stations, London, cities and events | %s' % BRAND,
                  'Every %s route, organised by airport, cruise port, station, London area, town, county and event venue.' % BRAND, [('Home', '/'), ('Route hubs', '/hubs/')],
                  '<h1>All route hubs</h1><p class="lead">Every route on this site, organised by airport, cruise port, station, London area, town and event venue, and by county.</p>'
                  '<h2>By type</h2><ul class="grid">%s</ul><h2>By county</h2><ul class="grid">%s</ul>' % (hl, cl)))
# ---------- write ----------
os.makedirs(BAK, exist_ok=True)
made = skipped = 0; urls = []
for rel_dir, html in PAGES:
    p = os.path.join(ROOT, rel_dir, 'index.html')
    if os.path.exists(p) and MARK not in open(p, encoding='utf-8', errors='replace').read(): skipped += 1; print('EXISTS-NOT-OURS', rel_dir); continue
    if rel_dir in UNSAFE: print('UNSAFE', rel_dir); continue
    urls.append(DOM + '/' + rel_dir + '/'); made += 1
    if APPLY:
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(html)
if APPLY:
    cf = os.path.join(BAK, 'created.txt'); prev = open(cf).read().split() if os.path.exists(cf) else []
    newpaths = {urlparse(u).path for u in urls}
    gone = [u for u in prev if urlparse(u).path not in newpaths]
    stalehost = [u for u in prev if u not in set(urls) and urlparse(u).path in newpaths]
    for u in gone:   # pages this tool made on an earlier run that are no longer generated
        rp = os.path.join(ROOT, urlparse(u).path.strip('/'), 'index.html')
        if os.path.exists(rp) and MARK in open(rp, encoding='utf-8', errors='replace').read():
            os.remove(rp)
            try: os.rmdir(os.path.dirname(rp))
            except OSError: pass
    if gone: print('removed stale', len(gone), gone[:5])
    open(cf, 'w').write('\n'.join(urls))
    sm = os.path.join(ROOT, 'sitemap-hubs1227.xml')
    open(sm, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join('<url><loc>%s</loc></url>' % u for u in urls))
    smi = os.path.join(ROOT, 'sitemap.xml')
    if os.path.exists(smi):
        s = open(smi, encoding='utf-8').read()
        if not os.path.exists(os.path.join(BAK, 'sitemap.xml.bak')): shutil.copy2(smi, os.path.join(BAK, 'sitemap.xml.bak'))
        if '<sitemapindex' in s and 'sitemap-hubs1227.xml' not in s:
            s = s.replace('</sitemapindex>', '<sitemap><loc>%s/sitemap-hubs1227.xml</loc></sitemap>\n</sitemapindex>' % DOM)
        elif '<urlset' in s:
            for u in gone + stalehost: s = s.replace('<url><loc>%s</loc></url>\n' % u, '')
            have = set(re.findall(r'<loc>([^<]+)</loc>', s))
            add = ''.join('<url><loc>%s</loc></url>\n' % u for u in urls if u not in have)
            s = s.replace('</urlset>', add + '</urlset>')
        open(smi, 'w', encoding='utf-8').write(s)
cnt = collections.Counter(r.split('/')[0] if not r.startswith('hubs/') else '/'.join(r.split('/')[:2]) for r, _ in PAGES)
print('hubs1227 %s: pages=%d written=%d skipped=%d new_city_hubs=%d existing_city_hubs=%d counties=%d %s' % (SITE, len(PAGES), made, skipped, created_city, len(CITY) - created_city, len(made_cty), 'APPLIED' if APPLY else 'DRY'))
print('  by section', dict(cnt.most_common(14)))
