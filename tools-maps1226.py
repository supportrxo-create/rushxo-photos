#!/usr/bin/env python3
# maps1226: for every airport-transfer brand on the VPS
#  A. route map (pickup -> destination Google map, lazy iframe) on every route page   [marker rmap1226]
#  B. coverage map + grouped "areas we serve" list on each airport hub page           [marker cmap1226]
#  C. grouped HTML sitemap page (/site-map/ or /site-map.html) + footer link on all pages [marker smap1226]
# Usage: python3 maps1226.py [--apply] [--only=key,key] [--test=key:relpath]
import os, re, sys, glob, html as H, tarfile, collections, urllib.parse as U
APPLY = '--apply' in sys.argv
ONLY = next((a.split('=', 1)[1].split(',') for a in sys.argv if a.startswith('--only=')), None)
SITES = {
 'ath':  ('/docker/airporttaxihire/site', 'Airport Taxi Hire', '#f97316'),
 'banb': ('/docker/banburytaxis/site', 'Banbury Taxis', '#e5a040'),
 'gat':  ('/docker/gatwick-airporttaxis/site', 'Gatwick Airport Taxis', '#2563eb'),
 'glt':  ('/docker/getlondontransfer/html', 'Get London Transfer', '#f59e0b'),
 'hlt':  ('/docker/heathrowlicensedtaxis/html', 'Heathrow Licensed Taxis', '#2563eb'),
 'lt247':('/docker/lutontaxi247/html', 'Luton Taxi 247', '#16a34a'),
 'ltt':  ('/docker/lutontaxitransfers/html', 'Luton Taxi Transfers', '#16a34a'),
 'totg': ('/docker/taxionthego/html', 'Taxi On The Go', '#7c3aed'),
 'wfc':  ('/var/www/woodfordchauffeurcars.co.uk', 'Woodford Chauffeur Cars', '#c9a650'),
 'don':  ('/docker/taxidoncaster/site', 'Taxi Doncaster', '#0ea5e9'),
}
SKIPDIRS = {'_retired_pages', 'assets', 'corporate-admin', 'es', 'fr', 'go', 'live', 'llm', 'media', 'img', 'images', 'qw',
            'tools', 'us-cities', 'miami-cruise-transfers', 'wcc-corporate', 'booking', 'corporate', 'css', 'js', 'admin',
            'node_modules', 'wp-admin', 'api', 'site-backup-20261221-185108'}
AIR = {'heathrow': 'Heathrow Airport', 'gatwick': 'Gatwick Airport', 'stansted': 'Stansted Airport', 'luton': 'Luton Airport',
       'london-city': 'London City Airport', 'southend': 'Southend Airport', 'birmingham-airport': 'Birmingham Airport',
       'manchester-airport': 'Manchester Airport', 'east-midlands-airport': 'East Midlands Airport', 'bristol-airport': 'Bristol Airport',
       'leeds-bradford': 'Leeds Bradford Airport', 'doncaster-sheffield': 'Doncaster Sheffield Airport', 'liverpool-airport': 'Liverpool John Lennon Airport'}
SPECIAL = {'kings-cross': "King's Cross station, London", 'st-pancras': 'St Pancras International, London', 'london': 'Central London',
           'central-london': 'Central London', 'west-end': 'West End, London', 'city-of-london': 'City of London',
           'excel-london': 'ExCeL London', 'olympia-london': 'Olympia London', 'wembley-stadium': 'Wembley Stadium',
           'twickenham-stadium': 'Twickenham Stadium', 'harry-potter-studio-tour': 'Warner Bros. Studio Tour London, Leavesden',
           'southampton-cruise-port': 'Southampton Cruise Terminal', 'southampton-cruise-terminal': 'Southampton Cruise Terminal',
           'dover-cruise-port': 'Port of Dover', 'dover-cruise-terminal': 'Dover Cruise Terminal', 'cruise-terminal': 'Southampton Cruise Terminal',
           'tilbury-cruise-terminal': 'London International Cruise Terminal, Tilbury', 'bicester-village': 'Bicester Village',
           'soho-farmhouse': 'Soho Farmhouse, Great Tew', 'nec-birmingham': 'NEC Birmingham', 'southampton-central': 'Southampton Central station'}
SUFFIX = r'-(taxis?|transfers?|chauffeur|cabs?|minicab|car-service|private-hire|car|cars|price|fares?)$'
EXCL = re.compile(r'(blog/|guide|-vs-|how-|what-|why-|tips|cost|compare|questions|^site-index|sitemap|site-map|\.bak|404|50x|google)')

def place(tok):
    tok = tok.strip('-')
    if tok in SPECIAL: return SPECIAL[tok]
    for k, v in AIR.items():
        if tok == k or tok == k + '-airport' or tok.startswith(k + '-airport') or (tok.startswith(k) and tok.endswith('-airport')):
            return v
    if tok.endswith('-airport'):
        return ' '.join(w.capitalize() for w in tok.split('-'))
    return ' '.join(w.capitalize() for w in tok.split('-')) + ', UK'

def parse_route(slug):
    s = re.sub(SUFFIX, '', slug)
    s = re.sub(SUFFIX, '', s)
    if '-to-' not in s: return None
    a, b = s.split('-to-', 1)
    if not a or not b or len(a) > 40 or len(b) > 45: return None
    return place(a), place(b)

def url_of(rel):
    return '/' + rel[:-len('index.html')] if rel.endswith('index.html') else '/' + rel

def slug_of(rel):
    return os.path.basename(os.path.dirname(rel)) if rel.endswith('/index.html') else os.path.basename(rel)[:-5]

def iframe(src, title):
    return (f'<iframe title="{H.escape(title)}" src="{src}" width="100%" height="340" style="border:0;border-radius:12px;display:block" '
            f'loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>')

def wrap(mark, acc, inner):
    return (f'<!--{mark}--><section style="max-width:980px;margin:1.8rem auto;padding:0 1.3rem" class="{mark}">{inner}</section>')

def insert(h, block):
    for anchor in ('<!--relhub1226-->', '</main>', '<footer', '</body>'):
        i = h.rfind(anchor) if anchor != '<footer' else h.find(anchor)
        if i > 0: return h[:i] + block + h[i:]
    return None

def hub_key(slug):
    for k in AIR:
        base = k.replace('-airport', '')
        if re.fullmatch(rf'{base}(-airport)?(-(taxis?|transfers?|chauffeur|cabs?|minicabs?|pick-up))?', slug):
            return k
    return None

def group_of(slug, rel):
    if rel.startswith('blog/') or EXCL.search(slug): return 'Guides and advice'
    if hub_key(slug): return 'Airports'
    if 'cruise' in slug or re.search(r'port\b|-port-|harwich|tilbury|dover', slug): return 'Cruise and ports'
    if '-to-' in slug:
        for k in AIR:
            b = k.replace('-airport', '')
            if b in slug: return f'{AIR[k].replace(" Airport", "")} airport routes'
        return 'Other routes'
    if re.search(r'about|contact|terms|privacy|booking|fleet|vehicle|faq|reviews|cancellation|whatsapp', slug): return 'Company'
    return 'Areas and services'

report = []
for key, (root, brand, acc) in SITES.items():
    if ONLY and key not in ONLY: continue
    if not os.path.isdir(root): report.append(f'{key}: NO ROOT'); continue
    files = []
    for p in glob.glob(f'{root}/**/*.html', recursive=True):
        rel = os.path.relpath(p, root)
        if rel.split('/')[0] in SKIPDIRS or '.bak' in rel or re.search(r'(^|/)(404|50x)\.html$', rel): continue
        files.append(rel)
    flat = sum(1 for r in files if not r.endswith('index.html')) > sum(1 for r in files if r.endswith('/index.html'))
    smap_rel = 'site-map.html' if flat else 'site-map/index.html'
    smap_url = url_of(smap_rel)
    meta = {}
    groups = collections.defaultdict(list)
    hubs_routes = collections.defaultdict(list)
    for rel in files:
        if rel == smap_rel: continue
        try:
            with open(f'{root}/{rel}', encoding='utf-8', errors='surrogateescape') as fh: h = fh.read(400000)
        except Exception: continue
        if '<body' not in h or 'noindex' in h[:3000].lower(): continue
        slug = slug_of(rel); u = url_of(rel)
        m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
        name = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip()[:70] if m else slug.replace('-', ' ').title()
        if slug in ('', 'index', 'site') or u == '/': name = 'Home'
        groups[group_of(slug, rel)].append((name, u))
        r = None if (rel.startswith('blog/') or EXCL.search(slug)) else parse_route(slug)
        meta[rel] = (r, hub_key(slug), 'rmap1226' in h, 'cmap1226' in h, 'smap1226' in h)
        if r:
            disp = lambda x: x.replace(', UK', '')
            for k in AIR:
                b = k.replace('-airport', '')
                if re.search(rf'(^|-){b}(-|$)', slug):
                    fr, to = r
                    hubs_routes[k].append((disp(fr) if b not in fr.lower() else disp(to), u))
        del h
    rm = cm = fl = 0
    if APPLY:
        os.makedirs('/root/px/maps1226', exist_ok=True)
        tf = tarfile.open(f'/root/px/maps1226/{key}.tgz', 'w:gz')
    for rel, (r, hk, hasr, hasc, hass) in meta.items():
        if hasr and hasc and hass: continue
        if not r and not hk and hass: continue
        with open(f'{root}/{rel}', encoding='utf-8', errors='surrogateescape') as fh: h = fh.read()
        orig = h
        disp = lambda x: x.replace(', UK', '')
        if r and not hasr:
            fr, to = r
            src = 'https://maps.google.com/maps?saddr=' + U.quote_plus(fr) + '&daddr=' + U.quote_plus(to) + '&output=embed'
            inner = (f'<h2 style="color:{acc};font-size:1.2rem;margin:0 0 .6rem">Route map: {H.escape(disp(fr))} to {H.escape(disp(to))}</h2>'
                     + iframe(src, f'Map of the route from {disp(fr)} to {disp(to)}')
                     + '<p style="font-size:.85rem;opacity:.75;margin:.5rem 0 0">Map for guidance; your driver follows live traffic on the day.</p>')
            n = insert(h, wrap('rmap1226', acc, inner))
            if n: h = n; rm += 1
        if hk and not hasc:
            src = 'https://maps.google.com/maps?q=' + U.quote_plus(AIR[hk]) + '&z=9&output=embed'
            areas = sorted(set(hubs_routes.get(hk, [])))
            lis = ''.join(f'<li><a href="{u}">{H.escape(nm)}</a></li>' for nm, u in areas)
            inner = (f'<h2 style="color:{acc};font-size:1.2rem;margin:0 0 .6rem">Where we cover from {AIR[hk]}</h2>'
                     + iframe(src, f'Map of {AIR[hk]} and the areas {brand} covers')
                     + (f'<h3 style="font-size:1rem;margin:1rem 0 .4rem">Areas and routes we serve ({len(areas)})</h3>'
                        f'<ul style="columns:3 200px;column-gap:2rem;list-style:none;padding:0;line-height:1.8">{lis}</ul>' if areas else ''))
            n = insert(h, wrap('cmap1226', acc, inner))
            if n: h = n; cm += 1
        if not hass:
            link = f'<!--smap1226--><p style="text-align:center;font-size:.85rem;margin:.8rem 0"><a href="{smap_url}">Site map: all airports, routes and areas</a></p>'
            i = h.rfind('</footer>')
            n = h[:i] + link + h[i:] if i > 0 else (h.replace('</body>', link + '</body>', 1) if '</body>' in h else None)
            if n: h = n; fl += 1
        if APPLY and h != orig:
            tf.add(f'{root}/{rel}', arcname=rel)
            with open(f'{root}/{rel}', 'w', encoding='utf-8', errors='surrogateescape') as fh: fh.write(h)
        del h, orig
    # C. sitemap page
    order = ['Airports'] + sorted(g for g in groups if g.endswith('airport routes')) + ['Other routes', 'Cruise and ports', 'Areas and services', 'Guides and advice', 'Company']
    body = ''
    total = 0
    for g in order:
        items = sorted(set(groups.get(g, [])), key=lambda x: x[0].lower())
        if not items: continue
        total += len(items)
        lis = ''.join(f'<li><a href="{u}">{H.escape(n)}</a></li>' for n, u in items)
        body += (f'<h2 style="color:{acc};font-size:1.25rem;margin:2rem 0 .6rem">{g} ({len(items)})</h2>'
                 f'<ul style="columns:3 220px;column-gap:2rem;list-style:none;padding:0;line-height:1.8;margin:0">{lis}</ul>')
    canon = ''
    smap_html = (f'<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                 f'<title>Site map | {brand}</title><meta name="description" content="Every page on {brand}, grouped by airport, route, cruise port, area and guide.">'
                 f'<!--smap1226-->'
                 f'<style>body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;color:#1f2937;background:#fff}}'
                 f'header{{background:#111827;padding:1rem 1.3rem}}header a{{color:#fff;font-weight:700;text-decoration:none}}'
                 f'main{{max-width:1100px;margin:0 auto;padding:1.5rem 1.3rem 3rem}}a{{color:#1f2937}}li a:hover{{color:{acc}}}</style></head><body>'
                 f'<header><a href="/">{brand}</a></header><main><p style="font-size:.9rem"><a href="/">Home</a> › Site map</p>'
                 f'<h1 style="margin:.3rem 0 0">{brand}: site map</h1><p>All {total} pages, grouped by airport, route, cruise port, area and guide.</p>'
                 f'{body}</main></body></html>')
    report.append(f'{key:6} pages {len(meta):4} flat={flat} routemaps {rm:4} hubs {cm:2} footerlinks {fl:4} sitemap {smap_url} ({total} links)')
    if APPLY:
        tf.close()
        os.makedirs(os.path.dirname(f'{root}/{smap_rel}') or root, exist_ok=True)
        with open(f'{root}/{smap_rel}', 'w', encoding='utf-8') as fh: fh.write(smap_html)
    print(report[-1], flush=True)
print('APPLIED' if APPLY else 'DRY')
