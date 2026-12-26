#!/usr/bin/env python3
# wfccat1226: restructure Woodford Chauffeur Cars into primary categories.
#  Categories (hub):  Airport Transfers (/airport-transfers/) > airport hub
#                     Cruise Transfers (/cruise-transfers/) > Southampton hub
#                     Chauffeur Services (/vip-chauffeur/)
#                     Areas We Cover (/cities/)
#                     Travel Guides (/blog/)
#  1. Rewrites BreadcrumbList JSON-LD on every page to Home > Category > [Hub] > Page.
#  2. Rewrites the visible breadcrumb where a known breadcrumb container is found.
#  3. Adds a category directory to each category hub (marker wfccat1226).
#  4. Replaces nav.nv links with the primary categories (keeps Book Now).
# Dry by default (prints distribution + samples); --apply writes; backups /root/px/wfccat1226/bak.tgz
import os, re, sys, json, glob, html as H, tarfile, collections
ROOT = '/var/www/woodfordchauffeurcars.co.uk'
BASE = 'https://www.woodfordchauffeurcars.co.uk'
MARK = 'wfccat1226'
APPLY = '--apply' in sys.argv
SKIPDIRS = {'_retired_pages', 'assets', 'corporate-admin', 'es', 'fr', 'go', 'live', 'llm', 'media', 'img', 'images',
            'qw', 'tools', 'us-cities', 'miami-cruise-transfers', 'wcc-corporate', 'booking', 'corporate'}
CATS = {
 'airport': ('Airport Transfers', '/airport-transfers/'),
 'cruise':  ('Cruise Transfers', '/cruise-transfers/'),
 'service': ('Chauffeur Services', '/vip-chauffeur/'),
 'area':    ('Areas We Cover', '/cities/'),
 'guide':   ('Travel Guides', '/blog/'),
}
HUBS = {
 'heathrow': ('Heathrow', '/heathrow-airport-chauffeur.html'),
 'gatwick': ('Gatwick', '/gatwick-airport-chauffeur.html'),
 'stansted': ('Stansted', '/stansted-airport-chauffeur.html'),
 'luton': ('Luton', '/luton-airport-chauffeur.html'),
 'london-city': ('London City', '/london-city-airport-chauffeur.html'),
 'southend': ('Southend', '/southend-airport-chauffeur.html'),
 'southampton-cruise': ('Southampton', '/southampton-cruise-transfers.html'),
}
SERVICE = r'(wedding|funeral|event|theatre|school-run|corporate|executive-chauffeur|full-day|limousine|vip|ascot|marathon|hen-stag|luxury|jet-card|minibus|hospital|brand|tour|day-hire|chauffeur-hire|fleet|our-fleet|private-jet|wheelchair|pet-friendly|dog-friendly|new-years|christmas)'
GUIDE = r'(guide|-vs-|how-to|how-early|what-|why-|tips|explained|questions|charges|by-airline|egates|sim-cards|luggage-storage|tipping|traffic|accommodation|food-and-shopping|restaurants|half-term|policy|reviews)'

def classify(rel):
    s = rel[:-5] if rel.endswith('.html') else rel
    s = s.replace('/index', '').strip('/')
    top = s.split('/')[0]
    if top == 'blog': return 'guide', None
    if top in ('cities', 'areas-covered'): return 'area', None
    if top in ('cruise-transfers',): return 'cruise', None
    if top in ('vip-chauffeur', 'limousine', 'corporate-chauffeur', 'chewton-glen-chauffeur'): return 'service', None
    if top in ('airport-transfers', 'site-airport-transfers'): return 'airport', None
    if top in ('executive-routes', 'routes'): return 'airport', None
    if re.search(r'cruise|port-of|-port\b|harwich|tilbury|dover-|portsmouth-cruise|southampton-to-|getting-to-southampton|qeii|mayflower|horizon-cruise|ocean-cruise|pre-cruise|fly-cruise', s):
        return 'cruise', ('southampton-cruise' if 'southampton' in s else None)
    if s.startswith('site-index') or s in ('404', '50x', 'index', 'about', 'privacy', 'terms', 'contact', 'whatsapp', 'site-index'):
        return None, None
    if re.search(GUIDE, s): return 'guide', None
    if re.search(r'hotels-airport-transfer|-chauffeur-cars$|loughton|minicabs-near-me', s): return 'area', None
    if re.search(SERVICE, s): return 'service', None
    for k in ('london-city', 'heathrow', 'gatwick', 'stansted', 'luton', 'southend'):
        if k in s: return 'airport', k
    if re.search(r'airport|transfer|-to-', s): return 'airport', None
    return 'service', None

def url_of(rel):
    if rel.endswith('/index.html'): return '/' + rel[:-len('index.html')]
    return '/' + rel

SMALL = {'to', 'and', 'of', 'the', 'for', 'in', 'on', 'vs', 'at'}
def short_name(h, rel):
    s = os.path.basename(rel[:-11] if rel.endswith('/index.html') else rel[:-5])
    if '-to-' in s:
        s2 = re.sub(r'-(taxi|transfer|transfers|chauffeur|cab|car|cars)$', '', s)
        w = s2.split('-')
        return ' '.join(x if x in SMALL else x.capitalize() for x in w).replace('Excel', 'ExCeL')[:60]
    t = title_of(h, rel)
    t = re.split(r'\s[\u2013\u2014|-]\s|:\s|,\s', t)[0].strip()
    return (t[:57] + '...') if len(t) > 60 else t
def title_of(h, rel):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    t = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip() if m else ''
    if not t:
        m = re.search(r'<title>(.*?)</title>', h, re.S)
        t = H.unescape(m.group(1)).split('|')[0].split(' - ')[0].strip() if m else rel
    return t[:70]

pages = []
for p in glob.glob(f'{ROOT}/**/*.html', recursive=True):
    rel = os.path.relpath(p, ROOT)
    if rel.split('/')[0] in SKIPDIRS or '.bak' in rel or rel.startswith('google'): continue
    pages.append(rel)
pages.sort()

dist = collections.Counter(); hubkids = collections.defaultdict(list); samples = {}
changed = []; vis = 0; ldn = 0; navn = 0
for rel in pages:
    p = f'{ROOT}/{rel}'
    h = open(p, encoding='utf-8', errors='surrogateescape').read()
    cat, hub = classify(rel)
    u = url_of(rel)
    dist[(cat, hub)] += 1
    if not cat: continue
    cname, curl = CATS[cat]
    name = short_name(h, rel)
    trail = [('Home', '/'), (cname, curl)]
    if hub and HUBS[hub][1] != u: trail.append((HUBS[hub][0] + (' cruise transfers' if hub == 'southampton-cruise' else ' airport transfers'), HUBS[hub][1]))
    if u != curl: trail.append((name, u))
    if u not in (curl,) and not (hub and HUBS[hub][1] == u):
        hubkids[(hub or cat)].append((name, u))
    elif hub and HUBS[hub][1] == u:
        hubkids[cat].append((name, u))
    if len(samples) < 12 and (cat, hub) not in [(c, hb) for c, hb, _ in samples.values()]:
        samples[rel] = (cat, hub, ' > '.join(t for t, _ in trail))
    new = h
    # 1. JSON-LD breadcrumb
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, "item": BASE + l} for i, (t, l) in enumerate(trail)]}
    ldtxt = json.dumps(ld, ensure_ascii=False)
    rep = lambda mo: '<script type="application/ld+json">' + ldtxt + '</script>'
    new, n1 = re.subn(r'<script type="application/ld\+json">\s*\{[^<]*?"@type"\s*:\s*"BreadcrumbList".*?</script>', rep, new, count=1, flags=re.S)
    if n1 == 0 and '</head>' in new:
        new = new.replace('</head>', '<script type="application/ld+json">' + ldtxt + '</script></head>', 1); n1 = 1
    ldn += n1
    # 2. visible breadcrumb
    crumb_html = ' › '.join((f'<a href="{l}">{H.escape(t)}</a>' if i < len(trail) - 1 else H.escape(t)) for i, (t, l) in enumerate(trail))
    m = re.search(r'(<(nav|ol|div|p)[^>]*class="[^"]*crumb[^"]*"[^>]*>)(.*?)(</\2>)', new, re.S)
    if m and len(m.group(3)) < 1500:
        new = new[:m.start()] + m.group(1) + f'<!--{MARK}-->' + crumb_html + m.group(4) + new[m.end():]; vis += 1
    else:
        mm = re.search(r'(<main[^>]*>\s*(?:<div[^>]*>\s*){0,2})(<p[^>]*>\s*<a href="/"[^>]*>Home</a>.*?</p>)', new, re.S)
        if mm and len(mm.group(2)) < 800:
            ptag = re.match(r'<p[^>]*>', mm.group(2)).group(0)
            new = new[:mm.start(2)] + ptag + f'<!--{MARK}-->' + crumb_html + '</p>' + new[mm.end(2):]; vis += 1
    # 4. nav.nv
    nm = re.search(r'(<nav class="nv">)(.*?)(</nav>)', new, re.S)
    if nm:
        book = re.search(r'<a [^>]*class="bt[^"]*"[^>]*>Book Now</a>', nm.group(2))
        links = ''.join(f'<a href="{l}">{t}</a>' for t, l in [('Airport Transfers', '/airport-transfers/'), ('Cruise Transfers', '/cruise-transfers/'),
                                                              ('Chauffeur Services', '/vip-chauffeur/'), ('Areas', '/cities/'), ('Fleet', '/fleet.html')])
        new = new[:nm.start(2)] + links + (book.group(0) if book else '<a href="/booking/" class="bt bg">Book Now</a>') + new[nm.end(2):]
        navn += 1
    if new != h: changed.append((p, new))

# 3. hub directories
def directory(title, kids):
    kids = sorted(set(kids))
    lis = ''.join(f'<li><a href="{u}">{H.escape(t)}</a></li>' for t, u in kids)
    return (f'<!--{MARK}--><section style="max-width:1000px;margin:2rem auto;padding:0 1.3rem"><h2 style="color:#c9a650;font-size:1.2rem">{title}</h2>'
            f'<ul style="columns:3 220px;column-gap:2rem;list-style:none;padding:0;line-height:1.9">{lis}</ul></section>')
hubfiles = {}
for key, (t, u) in list(CATS.items()):
    sub = []
    if key == 'airport':
        sub = [(HUBS[k][0] + ' airport transfers', HUBS[k][1]) for k in ('heathrow', 'gatwick', 'stansted', 'luton', 'london-city', 'southend')]
    if key == 'cruise':
        sub = [('Southampton cruise transfers', HUBS['southampton-cruise'][1])]
    hubfiles[u] = (f'All {t.lower()}', sub + hubkids.get(key, []))
for k, (t, u) in HUBS.items():
    hubfiles[u] = (f'All {t} routes', hubkids.get(k, []))
hubn = 0
for u, (title, kids) in hubfiles.items():
    rel = u.strip('/') + ('/index.html' if u.endswith('/') else '')
    p = f'{ROOT}/{rel}'
    if not os.path.exists(p): print('NOHUB', u); continue
    cur = dict(changed).get(p) or open(p, encoding='utf-8', errors='surrogateescape').read()
    cur = re.sub(rf'<!--{MARK}--><section.*?</section>', '', cur, flags=re.S)
    if '</main>' in cur: cur = cur.replace('</main>', directory(title, kids) + '</main>', 1)
    else: cur = cur.replace('</body>', directory(title, kids) + '</body>', 1)
    changed = [(pp, nn) for pp, nn in changed if pp != p] + [(p, cur)]
    hubn += 1
    print(f'HUB {u:42} {len(kids)} links')

print('pages', len(pages), 'changed', len(changed), 'jsonld', ldn, 'visible', vis, 'nav', navn, 'hubs', hubn)
for (c, hb), n in sorted(dist.items(), key=lambda x: -x[1]): print(f'  {str(c):8} {str(hb):20} {n}')
for r, (c, hb, tr) in samples.items(): print('  e.g.', r[:44].ljust(44), tr)
if APPLY:
    os.makedirs('/root/px/wfccat1226', exist_ok=True)
    with tarfile.open('/root/px/wfccat1226/bak.tgz', 'w:gz') as tf:
        for p, _ in changed: tf.add(p, arcname=os.path.relpath(p, ROOT))
    for p, n in changed: open(p, 'w', encoding='utf-8', errors='surrogateescape').write(n)
    print('APPLIED')
else:
    print('DRY')
