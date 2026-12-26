#!/usr/bin/env python3
"""Area hubs for getlondontransfer.co.uk (2026-12-26).
/cities/ (master) + /cities/<area>/ for every place that has 3+ route pages.
Each hub lists every route page that starts or ends there, grouped by the other end,
so any route is home -> /cities/ -> hub -> route (3 clicks).  Pages that no link
reaches at all are listed on the master page.
  python3 tools-glthubs1226.py           dry run
  python3 tools-glthubs1226.py --apply   write pages, entry links, sitemap
Backups: /root/px/glthubs1226/"""
import os, re, sys, json, html, shutil, time, collections
ROOT = '/docker/getlondontransfer/html'; HOST = 'https://getlondontransfer.co.uk'
SHELL = ROOT + '/all-routes.html'; BOOK = '/booking.html'
APPLY = '--apply' in sys.argv; BK = '/root/px/glthubs1226'; os.makedirs(BK, exist_ok=True)
E = html.escape; P = '\u00a3'
REACH = json.load(open(sys.argv[sys.argv.index('--reach') + 1])) if '--reach' in sys.argv else {'unreachable': []}
def rd(f): return open(f, encoding='utf-8', errors='replace').read()
def fileof(p): return ROOT + (p + 'index.html' if p.endswith('/') else p)
LIVE = set()
for u in re.findall(r'<loc>\s*([^<]+?)\s*</loc>', rd(ROOT + '/sitemap.xml')):
    p = re.sub(r'^https?://[^/]+', '', u)
    if p.endswith('.html') and os.path.isfile(fileof(p)) and not re.match(r'/(ar|de|es|fr|it|nl|pl|pt|ro|tr|ur|hi|ru|zh|ja|ko)/', p):
        LIVE.add(p)
def stem(p): return p.rstrip('/').split('/')[-1][:-5]
TAIL = r'-(taxi|taxis|cab|cabs|transfer|transfers|chauffeur|minicab|private-hire|car-service|airport-taxi|cruise-taxi|cruise-transfer)$'
def norm(x):
    prev = None
    while prev != x:
        prev, x = x, re.sub(TAIL, '', x)
    return x
AIR = r'heathrow|gatwick|stansted|luton|london-city|city-airport|southend|biggin-hill|farnborough|airport|lhr|lgw|stn|ltn|lcy|cdg|schiphol|orly'
PORT = r'cruise|ferry|tilbury|harwich|dover|southampton|portsmouth|terminal|-port$|^port-'
STATION = r'station|paddington|euston|kings-cross|st-pancras|waterloo|victoria|liverpool-street|london-bridge|marylebone|cannon-street|charing-cross|eurostar|fenchurch|blackfriars'
EVENT = r'stadium|arena|racecourse|wembley|o2|twickenham-stadium|excel|olympia|ascot|lords|oval|festival|alexandra-palace|hyde-park|royal-albert-hall|theatre|legoland|thorpe-park|warner-bros|bicester-village|bluewater|emirates|tottenham-hotspur|london-stadium'
def classify(o):
    for n, rx in (('Airports', AIR), ('Cruise ports & ferries', PORT), ('Stations', STATION), ('Events & venues', EVENT)):
        if re.search(rx, o): return n
    return 'Areas, towns & cities'
SMALL = {'and', 'of', 'to', 'the', 'upon', 'on', 'in'}
UP = {'lhr', 'lgw', 'stn', 'ltn', 'lcy', 'o2', 'cdg', 'uk', 'qe2', 'qeii', 'msc', 'p&o', 'ss', 'nhs'}
def nice(s):
    w = s.replace('-', ' ').split()
    return ' '.join(x.upper() if x in UP else (x if (i and x in SMALL) else x.capitalize()) for i, x in enumerate(w))
def title_of(p):
    return nice(stem(p)).replace(' To ', ' to ')
# --- group routes by each end
ENDS = collections.defaultdict(list)
for p in LIVE:
    parts = stem(p).split('-to-')
    if len(parts) != 2: continue
    a, b = norm(parts[0]), norm(parts[1])
    if not a or not b or a == b: continue
    ENDS[a].append((p, b)); ENDS[b].append((p, a))
HUBS = sorted(k for k, v in ENDS.items() if len(v) >= 3 and re.fullmatch(r'[a-z0-9-]{2,60}', k))
print('live route-ish pages', len(LIVE), '| ends', len(ENDS), '| hubs (3+ routes)', len(HUBS))
covered = set(p for k in HUBS for p, _ in ENDS[k])
routes = set(p for v in ENDS.values() for p, _ in v)
print('route pages linked from a hub', len(covered), 'of', len(routes))
# fares
FARE = {}
def fare_of(p):
    if p not in FARE:
        v = None
        try:
            h = open(fileof(p), encoding='utf-8', errors='replace').read(150000)
            t = re.search(r'<title>(.*?)</title>', h, re.S)
            for src in ([t.group(1)] if t else []) + [re.sub(r'<[^>]+>', ' ', h)]:
                m = re.search(r'(?i)(?:from|begin at|starts? at)\s*' + P + r'\s?(\d{2,4})\b', src)
                if m: v = int(m.group(1)); break
        except OSError: pass
        FARE[p] = v if v and 15 <= v <= 3000 else None
    return FARE[p]
SH = rd(SHELL)
CSS = '<style id="glthub1226">.ch-wrap{max-width:1120px;margin:0 auto;padding:0 18px}.ch-hero{padding:34px 0 18px}.ch-lead{font-size:1.06rem;line-height:1.65;max-width:820px}.ch-sec{padding:16px 0;border-top:1px solid rgba(127,127,127,.18)}.ch-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:6px 18px;list-style:none;padding:0;margin:0}.ch-grid li a{display:block;padding:6px 0;text-decoration:none;border-bottom:1px dashed rgba(127,127,127,.3)}.ch-grid li a:hover{text-decoration:underline}.ch-fare{float:right;font-size:.85rem;font-weight:700;opacity:.8}.ch-crumb{font-size:.9rem;opacity:.8}.ch-crumb a{text-decoration:none}.ch-jump a{display:inline-block;margin:0 10px 6px 0}.ch-cta{display:inline-block;margin-top:8px;padding:11px 20px;border-radius:10px;font-weight:700;text-decoration:none;border:2px solid currentColor}</style>'
def build(path, title, desc, main, ld):
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), SH, count=1, flags=re.S)
    h = re.sub(r'<meta name="description"[^>]*>', '<meta name="description" content="%s">' % E(desc), h, count=1)
    h = re.sub(r'<link rel="canonical"[^>]*>', '<link rel="canonical" href="%s">' % (HOST + path), h, count=1)
    for k, v in (('og:title', title), ('og:description', desc), ('og:url', HOST + path), ('twitter:title', title), ('twitter:description', desc)):
        h = re.sub(r'(<meta[^>]+(?:property|name)="%s"[^>]+content=")[^"]*' % k, lambda m: m.group(1) + E(v), h)
    h = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?</script>', '', h, flags=re.S)
    h = h.replace('</head>', ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld) + '\n</head>', 1)
    i, j = h.index('<main'), h.index('</main>')
    h = h[:i] + re.match(r'<main[^>]*>', h[i:]).group(0) + main + h[j:]
    assert h.count('<title>') == 1 and h.count('rel="canonical"') == 1
    return h
def ul(items):
    out = []
    for p, label in items:
        f = fare_of(p)
        out.append('<li><a href="%s">%s%s</a></li>' % (p, E(label), ' <span class="ch-fare">from %s%d</span>' % (P, f) if f else ''))
    return '<ul class="ch-grid">' + ''.join(out) + '</ul>'
def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": HOST + u} for i, (n, u) in enumerate(items)]}
def hub(k):
    name = nice(k); path = '/cities/%s/' % k
    g = collections.OrderedDict((x, []) for x in ('Airports', 'Cruise ports & ferries', 'Stations', 'Events & venues', 'Areas, towns & cities'))
    for p, other in sorted(ENDS[k], key=lambda x: title_of(x[0])):
        g[classify(other)].append((p, title_of(p)))
    n = len(ENDS[k])
    title = '%s Transfers: Airports, Stations & Routes | Get London Transfer' % name
    if len(title) > 70: title = '%s Transfers & Routes | Get London Transfer' % name
    desc = 'All %d fixed-fare transfer routes to and from %s: airports, cruise ports, stations, venues and nearby areas, each with its own fare page.' % (n, name)
    m = [CSS, '<div class="ch-wrap"><p class="ch-crumb"><a href="/">Home</a> › <a href="/cities/">Areas &amp; cities</a> › %s</p>' % E(name),
         '<div class="ch-hero"><h1>%s transfers</h1><p class="ch-lead">Every route we run to and from %s, grouped by where you are going. Each link opens the route page with its fixed fare and booking details.</p><a class="ch-cta" href="%s">Get a fixed-fare quote</a></div>' % (E(name), E(name), BOOK)]
    for t, items in g.items():
        if items: m.append('<section class="ch-sec"><h2>%s</h2>%s</section>' % (E(t), ul(items)))
    m.append('<section class="ch-sec"><p><a href="/cities/">← All areas and cities</a> · <a href="/areas-we-cover.html">Areas we cover</a> · <a href="/all-routes.html">All routes</a></p></section></div>')
    return path, build(path, title, desc, ''.join(m), [crumbs([('Home', '/'), ('Areas & cities', '/cities/'), (name, path)])]), n
def master():
    path = '/cities/'
    by = collections.defaultdict(list)
    for k in HUBS:
        by[classify(k) if classify(k) != 'Areas, towns & cities' else (k[0].upper() if k[0].isalpha() else '#')].append(k)
    order = [x for x in ('Airports', 'Cruise ports & ferries', 'Stations', 'Events & venues') if x in by] + sorted(x for x in by if len(x) <= 1)
    m = [CSS, '<div class="ch-wrap"><div class="ch-hero"><h1>Areas, cities and places we cover</h1><p class="ch-lead">Choose an area, airport, station or venue to see every transfer route we run to and from it, each with its own fixed fare. %d hubs in total.</p><a class="ch-cta" href="%s">Get a fixed-fare quote</a></div>' % (len(HUBS), BOOK)]
    m.append('<section class="ch-sec"><p class="ch-jump">%s</p></section>' % ''.join('<a href="#g-%s">%s</a>' % (re.sub(r'\W+', '', x).lower() or 'num', E(x)) for x in order))
    for x in order:
        m.append('<section class="ch-sec" id="g-%s"><h2>%s</h2><ul class="ch-grid">%s</ul></section>' % (re.sub(r'\W+', '', x).lower() or 'num', E(x), ''.join('<li><a href="/cities/%s/">%s</a></li>' % (k, E(nice(k))) for k in sorted(by[x]))))
    extra = [p for p in REACH['unreachable'] if p.endswith('.html') and os.path.isfile(fileof(p))]
    if extra:
        m.append('<section class="ch-sec"><h2>More guides</h2>%s</section>' % ul([(p, title_of(p)) for p in extra]))
    m.append('</div>')
    return path, build(path, 'Areas, Cities & Places We Cover | Get London Transfer', 'Browse %d area hubs: every fixed-fare transfer route to and from each London borough, town, airport, station and venue we cover.' % len(HUBS), ''.join(m), [crumbs([('Home', '/'), ('Areas & cities', path)])]), extra
mp, mh, extra = master()
pages = [(mp, mh)]; st = []
for k in HUBS:
    p, h, n = hub(k); pages.append((p, h)); st.append((n, k))
st.sort()
print('hub sizes: min %d median %d max %d' % (st[0][0], st[len(st)//2][0], st[-1][0]), '| biggest', st[-5:])
print('unreachable pages listed on master', len(extra))
print('fares found for %d of %d links' % (sum(1 for v in FARE.values() if v), len(FARE)))
print('clash with existing files', [p for p, _ in pages if os.path.isfile(fileof(p))][:5])
if not APPLY:
    for p, h in pages[:2]:
        open(BK + '/sample-' + (p.strip('/').replace('/', '_') or 'master') + '.html', 'w', encoding='utf-8').write(h)
    print('dry run; samples in', BK); sys.exit()
ts = time.strftime('%Y%m%d-%H%M%S'); ref = os.stat(SHELL)
for p, h in pages:
    f = fileof(p); os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8').write(h); os.chown(f, ref.st_uid, ref.st_gid); os.chown(os.path.dirname(f), ref.st_uid, ref.st_gid)
os.chown(ROOT + '/cities', ref.st_uid, ref.st_gid)
print('written', len(pages))
# entry links: homepage, areas-we-cover, all-routes
blk = '<p id="glthubs1226" style="margin:14px 0"><a href="/cities/"><strong>Browse all %d area hubs</strong></a>: every route to and from each borough, town, airport and station.</p>' % len(HUBS)
for name in ('index.html', 'areas-we-cover.html', 'all-routes.html'):
    f = ROOT + '/' + name; s = rd(f)
    if 'id="glthubs1226"' in s: print(name, 'already linked'); continue
    m = re.search(r'<main[^>]*>', s)
    h1 = s.find('</h1>', m.end() if m else 0)
    k = h1 + 5 if h1 > 0 else (m.end() if m else -1)
    if k < 0: print(name, 'NO SPOT'); continue
    shutil.copy2(f, BK + '/' + name + '.bak-' + ts); st_ = os.stat(f)
    open(f, 'w', encoding='utf-8').write(s[:k] + blk + s[k:]); os.chown(f, st_.st_uid, st_.st_gid)
    print(name, 'linked')
sm = ROOT + '/sitemap.xml'; s = rd(sm); shutil.copy2(sm, BK + '/sitemap.xml.bak-' + ts)
add = ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (HOST, p, time.strftime('%Y-%m-%d')) for p, _ in pages if '<loc>%s%s</loc>' % (HOST, p) not in s)
open(sm, 'w', encoding='utf-8').write(s.replace('</urlset>', add + '</urlset>'))
print('sitemap +%d urls' % add.count('<url>'))
