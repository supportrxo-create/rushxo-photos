#!/usr/bin/env python3
"""City hubs for woodfordchauffeurcars.co.uk (WFC) and rushxo.co.uk  (2026-12-26)

Builds /cities/ (master) and /cities/<slug>/ (one hub per city) on each site from:
  - data-cityhubs1226.json  (DeepSeek copy, rule-bound: no prices/times/distances)
  - the site's own live URLs (sitemaps), so every link points at a page that exists.

Each hub links to: the city's own route pages grouped by the other end
(airports, cruise ports, London stations, events/venues, other towns), the
site-wide airport / cruise / station / venue pages, and nearby towns in the
same county.  Copy fields are split between the sites so neither repeats the other.

Usage on the VPS:
  python3 tools-cityhubs1226.py wfc          # dry run: counts + samples
  python3 tools-cityhubs1226.py wfc --apply  # write pages, header link, sitemap
  python3 tools-cityhubs1226.py rx  --apply
Backups: /root/px/cityhubs1226/<site>/
"""
import os, re, sys, json, html, glob, shutil, time, collections

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'data-cityhubs1226.json'), encoding='utf-8'))
SITE = sys.argv[1]
APPLY = '--apply' in sys.argv
BK = '/root/px/cityhubs1226/' + SITE
os.makedirs(BK, exist_ok=True)
E = html.escape

if SITE == 'wfc':
    ROOT = '/var/www/woodfordchauffeurcars.co.uk'
    HOST = 'https://www.woodfordchauffeurcars.co.uk'
    BRAND = 'Woodford Chauffeur Cars'
    SHELL = ROOT + '/routes-to-heathrow.html'
    BOOK = '/booking/'
    SITEMAPS = [ROOT + '/sitemap.xml']
    CITIES = """abingdon alton amersham andover ashford aylesbury banbury barnet basildon basingstoke beaconsfield bedford bedfordshire berkshire bexhill bicester biggleswade bishops-stortford bognor-regis bracknell brentwood brighton bromley buckinghamshire burgess-hill camberley canterbury chatham chelmsford chesham chichester colchester crawley crowborough croydon dartford didcot dorking dover dunstable ealing east-london east-of-england east-sussex eastbourne eastleigh enfield epsom essex fareham farnham folkestone gillingham gravesend grays greenwich guildford hailsham hampshire harlow harrow hastings hatfield haywards-heath hemel-hempstead henley-on-thames hertford hertfordshire high-wycombe horsham hounslow kent kingston leatherhead leighton-buzzard lewes luton maidenhead maidstone marlow milton-keynes newbury north-london oxford oxfordshire portsmouth princes-risborough reading redhill reigate richmond rochester romford sandhurst sevenoaks sittingbourne slough south-london southampton southend st-albans stevenage surrey thame tonbridge tunbridge-wells uckfield watford welwyn west-london west-of-england west-sussex weybridge wimbledon winchester windsor witney woking wokingham worthing birmingham bournemouth bristol-bath cambridge canary-wharf cardiff city-of-london covent-garden-strand-soho hampstead islington-kings-cross kensington-chelsea mayfair-westminster poole salisbury south-bank-london-bridge weymouth
        woodford-green south-woodford chigwell buckhurst-hill loughton wanstead chingford ilford manchester leeds liverpool york edinburgh exeter norwich nottingham cheltenham stratford-upon-avon harwich tilbury plymouth falmouth hull newcastle""".split()
    ALIAS = {'kingston': ['kingston-upon-thames'], 'loughton': ['loughton-epping'], 'ilford': ['ilford-redbridge'], 'newcastle': ['newcastle-port-of-tyne'], 'woodford-green': ['woodford']}
    HOME = ['woodford-green', 'south-woodford', 'chigwell', 'buckhurst-hill', 'loughton', 'wanstead', 'chingford', 'ilford']
    FIXED = {
        'Airports': ['/heathrow-airport-chauffeur.html', '/gatwick-airport-chauffeur.html', '/stansted-airport-chauffeur.html', '/luton-airport-chauffeur.html', '/london-city-airport-chauffeur.html', '/southend-airport-chauffeur.html', '/southampton-airport-chauffeur.html', '/farnborough-airport-chauffeur.html', '/airport-transfers/biggin-hill-airport-chauffeur/', '/airport-transfers/'],
        'Cruise ports': ['/southampton-cruise-terminals.html', '/ocean-cruise-terminal-southampton.html', '/mayflower-cruise-terminal-southampton.html', '/city-cruise-terminal-southampton.html', '/horizon-cruise-terminal-southampton.html', '/qeii-cruise-terminal-southampton.html', '/dover-cruise-terminal-transfers.html', '/tilbury-london-cruise-terminal-transfers.html', '/portsmouth-cruise-terminal-transfers.html', '/harwich-cruise-terminal-transfers.html'],
        'London stations': ['/southampton-cruise-terminal-to-waterloo.html', '/southampton-cruise-terminal-to-paddington.html', '/southampton-cruise-terminal-to-euston.html', '/southampton-cruise-terminal-to-kings-cross.html', '/southampton-cruise-terminal-to-st-pancras.html', '/heathrow-to-paddington-transfer.html', '/heathrow-to-st-pancras-transfer.html', '/routes/woodford-to-liverpool-street-chauffeur/', '/routes/woodford-to-kings-cross-chauffeur/'],
        'Events & venues': ['/heathrow-to-wembley-stadium-taxi.html', '/heathrow-to-o2-arena-taxi.html', '/heathrow-to-twickenham-stadium-taxi.html', '/heathrow-to-excel-london-taxi.html', '/heathrow-to-olympia-london-taxi.html', '/royal-ascot-chauffeur-transfer.html', '/cheltenham-festival-transfers.html', '/london-marathon-transfers.html', '/event-chauffeur-london.html', '/vip-chauffeur/'],
    }
    NAV_ANCHOR = '<a href="/about.html">About</a>'
    NAV_LINK = '<a href="/cities/">Cities</a>'
else:
    ROOT = '/var/www/rushxo.co.uk'
    HOST = 'https://rushxo.co.uk'
    BRAND = 'Rushxo'
    SHELL = ROOT + '/all-routes.html'
    BOOK = '/rushxo-booking.html'
    SITEMAPS = sorted(glob.glob(ROOT + '/sitemap*.xml'))
    CITIES = "milton-keynes cheltenham canterbury cambridge brighton reading portsmouth oxford dartford winchester salisbury leicester coventry swindon northampton ipswich bath woking windsor watford warwick tunbridge-wells stevenage st-albans slough sevenoaks peterborough norwich newbury margate maidstone horsham high-wycombe hastings guildford folkestone eastbourne dover colchester chelmsford bristol bedford basingstoke aylesbury ashford bournemouth manchester birmingham".split()
    ALIAS = {}
    HOME = []
    FIXED = {
        'Airports': ['/heathrow-airport-transfers.html', '/gatwick-airport-transfer.html', '/stansted-airport-transfer.html', '/luton-airport-transfer.html', '/london-city-airport-transfer.html', '/southend-airport-transfer.html', '/airport-transfers.html'],
        'Cruise ports': ['/southampton-cruise-transfer.html', '/southampton-cruise-port-transfers.html', '/dover-transfers.html', '/tilbury-cruise-terminal-transfers.html', '/portsmouth-cruise-port-transfers.html', '/harwich-cruise-port-airport-transfers.html', '/cruise-transfers.html'],
        'London stations': ['/kings-cross-transfers.html', '/st-pancras-transfers.html', '/eurostar-transfers.html', '/london-paddington-transfers.html', '/paddington-transfers.html', '/victoria-transfers.html', '/waterloo-transfers.html', '/london-marylebone-transfers.html', '/liverpool-street-station-to-heathrow-taxi.html', '/train-station-transfers.html'],
        'Events & venues': ['/wembley-stadium-transfers.html', '/twickenham-stadium-transfers.html', '/excel-london-transfers.html', '/emirates-stadium-transfers.html', '/london-stadium-transfers.html', '/royal-albert-hall-transfers.html', '/olympia-london-transfers.html', '/ascot-racecourse-transfers.html', '/the-oval-transfers.html', '/event-venue-transfers.html'],
    }
    NAV_ANCHOR = None
    NAV_LINK = None

FIXED_H = {'Airports': 'Airport transfer guides', 'Cruise ports': 'Cruise port guides', 'London stations': 'London station transfers', 'Events & venues': 'Event and venue transfers'}

# ---------------------------------------------------------------- live URLs
def rd(p):
    return open(p, encoding='utf-8', errors='replace').read()
def path_of(u):
    return re.sub(r'^https?://[^/]+', '', u.strip())
def exists(p):
    f = ROOT + (p + 'index.html' if p.endswith('/') else p)
    return os.path.isfile(f)
LIVE = set()
for sm in SITEMAPS:
    for u in re.findall(r'<loc>\s*([^<]+?)\s*</loc>', rd(sm)):
        p = path_of(u)
        if p.endswith('.xml'):
            continue
        if exists(p):
            LIVE.add(p)
LIVE.discard('/')
# 2026-12-26 link audit: sitemap URLs the serving layers redirect. Twins are swapped
# for their target; anything landing on a general page is dropped.
SWAP = {'/canterbury-to-southampton-cruise-terminal-taxi.html': '/canterbury-to-southampton-cruise-port-taxi.html',
        '/heathrow-airport-transfers.html': '/heathrow-airport-transfer.html',
        '/southampton-cruise-port-transfers.html': '/southampton-cruise-transfers.html'}
DROP = {'/routes/woodford-to-kings-cross-chauffeur/', '/routes/woodford-to-liverpool-street-chauffeur/'} if SITE == 'wfc' else {
        '/cruise-transfers.html', '/dartford-to-gatwick-taxi.html', '/dartford-to-heathrow-taxi.html', '/dartford-to-luton-taxi.html',
        '/dartford-to-stansted-taxi.html', '/maidstone-to-gatwick-taxi.html', '/milton-keynes-to-stansted-taxi.html',
        '/sevenoaks-to-gatwick-taxi.html', '/tunbridge-wells-to-gatwick-taxi.html',
        '/peterborough-luton-pre-book-vs-uber.html', '/dartford-heathrow-payment-methods.html'}
if SITE == 'wfc':
    SWAP = {}
for a, b in SWAP.items():
    if a in LIVE:
        LIVE.discard(a); LIVE.add(b)
LIVE -= DROP
for g in FIXED:
    FIXED[g] = list(dict.fromkeys(SWAP.get(x, x) for x in FIXED[g] if x not in DROP))
print('live urls (sitemap)', len(LIVE))

# 2026-12-26: route pages that serve 200 but are missing from the sitemap ---------
import subprocess, concurrent.futures
HOSTNAME = HOST.split('//')[1]
def disk_pages():
    out = set()
    for f in glob.glob(ROOT + '/**/*.html', recursive=True):
        rel = f[len(ROOT):]
        if re.search(r'/(_|\.)|/cities/|/amp/|bak|backup|/blog/|/(ar|de|es|fr|it|nl|pl|ro|tr|ur|hi|ru|zh)/', rel) or re.search(r'\.(bak|orig)', rel):
            continue
        out.add(rel[:-len('index.html')] if rel.endswith('/index.html') else rel)
    return out
def curl_ok(p):
    r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code} %{redirect_url}', '--max-time', '20',
                        '--resolve', HOSTNAME + ':443:127.0.0.1', 'https://' + HOSTNAME + p], capture_output=True, text=True)
    return r.stdout.strip() == '200'
def page_ok(p):
    """'ok' (indexable, self-canonical, 200), 'noindex' (200 but noindex), ('canon', target) or None."""
    f = ROOT + (p + 'index.html' if p.endswith('/') else p)
    try:
        h = open(f, encoding='utf-8', errors='replace').read(60000)
    except OSError:
        return None
    c = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', h) or re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]*rel=["\']canonical', h)
    if c and path_of(c.group(1)) != p:
        t = path_of(c.group(1))
        return ('canon', t) if t != '/' and t in LIVE | disk_set and curl_ok(t) else None
    if not curl_ok(p):
        return None
    return 'noindex' if re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', h, re.I) else 'ok'
EXTRA = set(); LINKONLY = set(); disk_set = set()
def find_extra():
    cand = []
    disk_set.update(disk_pages())
    hubslugs = [c for c in CITIES] + [a for v in ALIAS.values() for a in v]
    for p in disk_pages() - LIVE:
        st = stem(p); parts = st.split('-to-')
        if len(parts) == 2 and any(city_match(parts[0], c) or city_match(parts[1], c) for c in hubslugs):
            cand.append(p)
        elif len(parts) == 1 and any(city_match(st, c) or st.startswith(c + '-') or re.fullmatch(r'[a-z]+-' + re.escape(c) + r'-(taxi|transfers|chauffeur)', st) for c in hubslugs):
            cand.append(p)
    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        for p, r in zip(cand, ex.map(page_ok, cand)):
            if r == 'ok':
                EXTRA.add(p)
            elif r == 'noindex':
                LINKONLY.add(p)
            elif isinstance(r, tuple) and r[1] not in LIVE:
                LINKONLY.add(r[1])
    print('off-sitemap candidates', len(cand), '-> indexable', len(EXTRA), '| link-only (noindex or canonical target)', len(LINKONLY))


def stem(p):
    s = p.rstrip('/').split('/')[-1]
    return s[:-5] if s.endswith('.html') else s
TAIL = r'-(taxi|taxis|cab|cabs|transfer|transfers|chauffeur|chauffeurs|chauffeur-service|chauffeur-cars|executive-transfer|executive-car|private-car)$'
def norm(part):
    prev = None
    while prev != part:
        prev, part = part, re.sub(TAIL, '', part)
    return part
def city_match(part, slug):
    n = norm(part)
    SUF = r'([a-z]{1,2}\d{1,2}[a-z]?|station|railway-station|airport|airport-[a-z]{3}|international|central|city-centre|town-centre|new-street|moor-street|snow-hill|piccadilly|oxford-road|lime-street|temple-meads|parkway|spa|cruise-port|cruise-terminal|ferry-port|ferry-terminal|port|university|hospital|racecourse)'
    return n == slug or re.fullmatch(re.escape(slug) + '-' + SUF, n) is not None

AIR = r'heathrow|gatwick|stansted|luton|london-city|city-airport|southend|biggin-hill|farnborough|birmingham-airport|bristol-airport|southampton-airport|manchester-airport|east-midlands|airport'
PORT = r'cruise|ferry|tilbury|harwich|terminal|-port$|-port-|^port-'
STATION = r'station|paddington|euston|kings-cross|st-pancras|waterloo|victoria|liverpool-street|london-bridge|marylebone|cannon-street|charing-cross|eurostar|fenchurch'
EVENT = r'stadium|arena|racecourse|wembley|o2|twickenham|excel|olympia|ascot|epsom-downs|lords|oval|silverstone|goodwood|festival|brands-hatch|alexandra-palace|hyde-park|wimbledon-championships|royal-albert-hall|theatre|legoland|thorpe-park|warner-bros|bicester-village|bluewater|anfield|old-trafford|etihad|villa-park|cottage|emirates|park-'
def classify(other):
    for name, rx in (('Airports', AIR), ('Cruise ports', PORT), ('London stations', STATION), ('Events & venues', EVENT)):
        if re.search(rx, other):
            return name
    return 'Other towns & cities'

def title_of(p):
    s = stem(p).replace('-', ' ')
    s = re.sub(r'\b(lhr|lgw|stn|ltn|lcy|o2|qeii|mk|uk|bst|ac|nec)\b', lambda m: m.group(0).upper(), s)
    return ' '.join(w if w.isupper() else w.capitalize() for w in s.split()).replace(' To ', ' to ').replace(' And ', ' and ').replace(' Of ', ' of ')

find_extra()
LIVE |= EXTRA | LINKONLY
LIVE -= DROP
print('live urls (with verified off-sitemap pages)', len(LIVE))

def links_for(slug):
    slugs = [slug] + ALIAS.get(slug, [])
    groups = collections.OrderedDict((k, []) for k in ('Airports', 'Cruise ports', 'London stations', 'Events & venues', 'Other towns & cities', 'Local pages'))
    seen = set()
    for p in sorted(LIVE):
        if p.startswith('/cities/'):
            continue
        st = stem(p)
        parts = st.split('-to-')
        hit = None
        for s in slugs:
            if len(parts) == 2:
                if city_match(parts[0], s):
                    hit = ('route', parts[1])
                elif city_match(parts[1], s):
                    hit = ('route', parts[0])
            elif len(parts) == 1 and re.fullmatch(r'[a-z]+-' + re.escape(s) + r'-(taxi|transfers|chauffeur)', st):
                hit = ('local', '')
            elif len(parts) == 1 and (st.startswith(s + '-') or st.endswith('-' + s) and st.startswith(('chauffeur-', 'chauffeur-day-trip-'))):
                hit = ('local', '')
            elif st in (s + '-taxi', s + '-transfers', 'chauffeur-' + s, s + '-chauffeur-cars', s + '-chauffeur-service', s + '-airport-taxi', 'taxis-from-' + s, s + '-area-taxi'):
                hit = ('local', '')
            if hit:
                break
        if not hit or p in seen:
            continue
        seen.add(p)
        g = 'Local pages' if hit[0] == 'local' else classify(norm(hit[1]))
        groups[g].append(p)
    return groups

# ---------------------------------------------------------------- page shell
SH = rd(SHELL)
def build_page(path, title, desc, main_html, ld):
    h = SH
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*"\s*/?>', '<meta name="description" content="%s">' % E(desc), h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*"\s*/?>', '<link rel="canonical" href="%s">' % (HOST + path), h, count=1)
    h = re.sub(r'<meta property="og:title" content="[^"]*"\s*/?>', '<meta property="og:title" content="%s">' % E(title), h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*"\s*/?>', '<meta property="og:description" content="%s">' % E(desc), h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*"\s*/?>', '<meta property="og:url" content="%s">' % (HOST + path), h, count=1)
    h = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?"(BreadcrumbList|FAQPage|ItemList|CollectionPage|WebPage)"(?:(?!</script>).)*?</script>', '', h, flags=re.S)
    h = h.replace('</head>', ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld) + '\n</head>', 1)
    i, j = h.index('<main'), h.index('</main>')
    mtag = re.match(r'<main[^>]*>', h[i:]).group(0)
    h = h[:i] + mtag + main_html + h[j:]
    if NAV_ANCHOR:
        hm = re.search(r'<header id="wcc-std">.*?</header>', h, re.S)
        if hm and '/cities/' not in hm.group(0):
            h = h[:hm.start()] + hm.group(0).replace(NAV_ANCHOR, NAV_LINK + NAV_ANCHOR, 1) + h[hm.end():]
    assert h.count('<title>') == 1 and h.count('rel="canonical"') == 1 and HOST + path in h
    return h

CSS = """<style id="cityhub1226">.ch-wrap{max-width:1120px;margin:0 auto;padding:0 18px}.ch-hero{padding:38px 0 22px}.ch-hero h1{margin:.2em 0 .4em}.ch-kick{letter-spacing:.14em;text-transform:uppercase;font-size:.78rem;font-weight:800;opacity:.75}.ch-lead{font-size:1.08rem;line-height:1.65;max-width:820px}.ch-cta{display:inline-block;margin:10px 10px 0 0;padding:12px 20px;border-radius:10px;font-weight:700;text-decoration:none;background:#c9a24a;color:#111}.ch-cta.alt{background:transparent;border:2px solid currentColor;color:inherit}.ch-facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:22px 0}.ch-fact{border:1px solid rgba(127,127,127,.25);border-radius:12px;padding:16px 18px}.ch-fact h3{margin:0 0 6px;font-size:1rem}.ch-fact p{margin:0;line-height:1.55}.ch-sec{padding:18px 0;border-top:1px solid rgba(127,127,127,.18)}.ch-sec h2{margin:.3em 0 .5em}.ch-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px 18px;list-style:none;padding:0;margin:0}.ch-grid li a{display:block;padding:7px 0;text-decoration:none;border-bottom:1px dashed rgba(127,127,127,.3)}.ch-grid li a:hover{text-decoration:underline}.ch-own{font-weight:700}.ch-pills{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}.ch-pills li{border:1px solid rgba(127,127,127,.35);border-radius:999px;padding:5px 12px}.ch-faq details{border:1px solid rgba(127,127,127,.25);border-radius:10px;padding:12px 16px;margin:8px 0}.ch-faq summary{font-weight:700;cursor:pointer}.ch-county h2{margin-top:1.4em}.ch-crumb{font-size:.9rem;opacity:.8}.ch-crumb a{text-decoration:none}.ch-fare{float:right;font-size:.85rem;font-weight:700;color:#8a6d1f;white-space:nowrap}</style>"""

FARE = {}
def fare_of(p):
    """The route page's own advertised starting fare (title first, then body), or None."""
    if p in FARE:
        return FARE[p]
    v = None
    f = ROOT + (p + 'index.html' if p.endswith('/') else p)
    try:
        h = open(f, encoding='utf-8', errors='replace').read(200000)
        t = re.search(r'<title>(.*?)</title>', h, re.S)
        for src in ([t.group(1)] if t else []) + [re.sub(r'<[^>]+>', ' ', h)]:
            m = re.search(r'(?i)(?:from|begin at|starts? at)\s*\u00a3\s?(\d{2,4})\b', src)
            if m:
                v = int(m.group(1)); break
    except OSError:
        pass
    FARE[p] = v if v and 20 <= v <= 2500 else None
    return FARE[p]

def ul(paths, own=False):
    def li(p):
        f = fare_of(p) if own else None
        badge = ' <span class="ch-fare">from \u00a3%d</span>' % f if f else ''
        return '<li><a%s href="%s">%s%s</a></li>' % (' class="ch-own"' if own else '', p, E(title_of(p)), badge)
    return '<ul class="ch-grid">' + ''.join(li(p) for p in paths) + '</ul>'

LABEL = {'South Glamorgan': 'Wales', 'Region': 'Wider regions'}
def lab(c):
    return LABEL.get(c, c)

def county_slug(c):
    return re.sub(r'[^a-z0-9]+', '-', c.lower()).strip('-')

HUBS = [c for c in CITIES if c in D]
missing = [c for c in CITIES if c not in D]
by_county = collections.defaultdict(list)
for c in HUBS:
    by_county[D[c]['county']].append(c)

def hub(slug):
    d = D[slug]; name = d['name']; county = d['county']
    groups = links_for(slug)
    own_n = sum(len(v) for v in groups.values())
    path = '/cities/%s/' % slug
    if SITE == 'wfc':
        title = '%s Chauffeur Transfers: Airports, Cruise Ports & Stations' % name
        desc = '%s Every chauffeur route we run from %s: airports, Southampton and Dover cruise terminals, London stations and event venues.' % (d['known'], name)
        intro = '<p class="ch-lead">%s %s</p>' % (E(d['known']), E(d['exec']))
        facts = [('Getting to the station', d['rail']), ('Places people travel to', d['venues'])]
        faq = d['faq']
        cta = '<a class="ch-cta" href="%s">Book a chauffeur</a><a class="ch-cta alt" href="/enquiry.html">Ask for a quote</a>' % BOOK
    else:
        title = 'Taxis from %s: Airports, Ports, Stations & Events | Rushxo' % name
        desc = 'Fixed-fare taxis from %s to every London airport, the cruise ports, major London stations and event venues. %s' % (name, d['tip'])
        intro = '<p class="ch-lead">%s</p>' % E(d['taxi'])
        facts = [('Which airport from %s?' % name, d['airports']), ('Local driver tip', d['tip'])]
        faq = [{'q': 'Which airport is easiest from %s?' % name, 'a': d['airports']},
               {'q': 'Anything to know before a pickup in %s?' % name, 'a': d['tip']}]
        cta = '<a class="ch-cta" href="%s">Get a fixed fare</a><a class="ch-cta alt" href="/contact.html">Contact us</a>' % BOOK
    if len(title) > 70:
        title = title.replace(': Airports, Cruise Ports & Stations', ' & Airport Transfers').replace(': Airports, Ports, Stations & Events', ': Airports & Ports')
    if len(desc) > 165:
        desc = desc[:162].rsplit(' ', 1)[0] + '…'
    m = [CSS, '<div class="ch-wrap">']
    m.append('<p class="ch-crumb"><a href="/">Home</a> › <a href="/cities/">Cities &amp; towns</a> › %s</p>' % E(name))
    m.append('<div class="ch-hero"><p class="ch-kick">%s · %s</p><h1>%s</h1>%s<div>%s</div></div>' % (E(lab(county)), 'City hub', E('%s: airports, cruise ports, stations and events' % name), intro, cta))
    m.append('<div class="ch-facts">' + ''.join('<div class="ch-fact"><h3>%s</h3><p>%s</p></div>' % (E(a), E(b)) for a, b in facts) + '</div>')
    m.append('<section class="ch-sec"><h2>Pickup areas around %s</h2><ul class="ch-pills">%s</ul></section>' % (E(name), ''.join('<li>%s</li>' % E(a) for a in d['areas'])))
    if own_n:
        m.append('<section class="ch-sec"><h2>Journeys from %s</h2><p>Every route page we run that starts or ends in %s, grouped by where you are going.</p>' % (E(name), E(name)))
        for g, ps in groups.items():
            if ps:
                m.append('<h3>%s</h3>%s' % (E(g), ul(ps, own=True)))
        m.append('</section>')
    for g, ps in FIXED.items():
        ps = [p for p in ps if p in LIVE or exists(p)]
        if ps:
            m.append('<section class="ch-sec"><h2>%s</h2>%s</section>' % (E(FIXED_H[g]), ul(ps)))
    near = [c for c in by_county.get(county, []) if c != slug][:14]
    cslug = county_slug(county)
    if cslug in HUBS and cslug != slug:
        near = [cslug] + [c for c in near if c != cslug]
    if near:
        m.append('<section class="ch-sec"><h2>Nearby towns in %s</h2><ul class="ch-grid">%s</ul></section>' % (E(lab(county) if county != 'Region' else 'the wider region'), ''.join('<li><a href="/cities/%s/">%s</a></li>' % (c, E(D[c]['name'])) for c in near)))
    m.append('<section class="ch-sec ch-faq"><h2>%s: common questions</h2>%s</section>' % (E(name), ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(f['q']), E(f['a'])) for f in faq)))
    m.append('<section class="ch-sec"><p><a href="/cities/">← All cities and towns we cover</a></p></section></div>')
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": HOST + "/"},
            {"@type": "ListItem", "position": 2, "name": "Cities & towns", "item": HOST + "/cities/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": HOST + path}]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f['q'], "acceptedAnswer": {"@type": "Answer", "text": f['a']}} for f in faq]}]
    return path, build_page(path, title, desc, ''.join(m), ld), own_n

MD = json.load(open(os.path.join(HERE, 'data-citiesmaster1226.json'), encoding='utf-8')) if SITE == 'wfc' else None

def intl_links():
    out = []
    for p in sorted(LIVE):
        st = stem(p)
        if re.fullmatch(r'/[a-z-]+-airport-transfer\.html', p) and st not in ('heathrow-airport-transfer',):
            out.append((p, st.replace('-airport-transfer', '').replace('-', ' ').title() + ' airport transfers'))
        elif p.startswith('/cruise-transfers/') and p.count('/') == 4:
            out.append((p, 'Cruise transfers: ' + p.split('/')[3].replace('-', ' ').title()))
        elif p.startswith('/us-cities/') and p.endswith('.html'):
            out.append((p, 'US cities: ' + st.replace('-', ' ').title()))
        elif p in ('/cruise-transfers/', '/cruise-transfers/worldwide-cruise-transfers/', '/cruise-transfers/international/', '/us-cities/', '/miami-cruise-transfers/'):
            out.append((p, {'/cruise-transfers/': 'Cruise transfers worldwide', '/cruise-transfers/worldwide-cruise-transfers/': 'Worldwide cruise transfers', '/cruise-transfers/international/': 'International cruise transfers', '/us-cities/': 'US city transfers', '/miami-cruise-transfers/': 'Miami cruise transfers'}[p]))
    return out

def master():
    path = '/cities/'
    if SITE != 'wfc':
        title = 'Cities & Towns We Cover | %s' % BRAND
        desc = 'Browse every city and town we pick up from: each hub links its airport, cruise port, London station and event routes.'
        m = [CSS, '<div class="ch-wrap"><div class="ch-hero"><p class="ch-kick">Directory</p><h1>Cities and towns we cover</h1><p class="ch-lead">Pick your city or town to see every journey we run from there: the airports, cruise terminals, London stations and event venues, plus nearby towns.</p><div><a class="ch-cta" href="%s">Book now</a></div></div>' % BOOK]
        for county in sorted(by_county, key=lambda c: (c == 'Region', lab(c))):
            cs = sorted(by_county[county], key=lambda c: D[c]['name'])
            m.append('<section class="ch-sec ch-county"><h2>%s</h2><ul class="ch-grid">%s</ul></section>' % (E(lab(county)), ''.join('<li><a href="/cities/%s/">%s</a></li>' % (c, E(D[c]['name'])) for c in cs)))
        m.append('</div>')
        faq = []
    else:
        title = 'Cities & Towns We Cover: Chauffeur Hubs | Woodford Chauffeur Cars'
        desc = 'Chauffeur hubs for %d UK cities and towns, from Woodford and Chigwell to Edinburgh: airports, cruise terminals, London stations and event venues.' % len(HUBS)
        md = MD; faq = md['faq']
        nav = ''.join('<a href="#%s">%s</a> · ' % (county_slug(lab(c)), E(lab(c))) for c in sorted(by_county, key=lambda c: (c == 'Region', lab(c))))
        m = [CSS, '<style>.ch-jump{font-size:.92rem;line-height:2}.ch-jump a{text-decoration:none;white-space:nowrap}.ch-steps{counter-reset:s;list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}.ch-steps li{border:1px solid rgba(127,127,127,.25);border-radius:12px;padding:14px 16px 14px 52px;position:relative}.ch-steps li:before{counter-increment:s;content:counter(s);position:absolute;left:14px;top:12px;width:28px;height:28px;border-radius:50%;background:#c9a24a;color:#111;font-weight:800;display:flex;align-items:center;justify-content:center}.ch-blurb{max-width:860px;margin:.2em 0 .8em;line-height:1.6}.ch-home{background:rgba(201,162,74,.10);border-radius:14px;padding:18px 20px;border-top:0}</style>',
             '<div class="ch-wrap"><div class="ch-hero"><p class="ch-kick">Directory · %d cities and towns</p><h1>Cities and towns we cover</h1>' % len(HUBS)]
        m.append(''.join('<p class="ch-lead">%s</p>' % E(x) for x in md['intro']))
        m.append('<div><a class="ch-cta" href="%s">Book a chauffeur</a><a class="ch-cta alt" href="/enquiry.html">Ask for a quote</a></div></div>' % BOOK)
        m.append('<section class="ch-sec"><h2>How it works</h2><ol class="ch-steps">%s</ol></section>' % ''.join('<li>%s</li>' % E(x) for x in md['how']))
        hs = [c for c in HOME if c in HUBS]
        m.append('<section class="ch-sec ch-home" id="home-patch"><h2>Our home patch: Woodford and Epping Forest</h2><p class="ch-blurb">%s</p><ul class="ch-grid">%s</ul></section>' % (E(md['home']), ''.join('<li><a class="ch-own" href="/cities/%s/">%s</a></li>' % (c, E(D[c]['name'])) for c in hs)))
        m.append('<section class="ch-sec"><h2>Jump to a county</h2><p class="ch-jump">%s</p></section>' % nav.rstrip(' · '))
        for county in sorted(by_county, key=lambda c: (c == 'Region', lab(c))):
            cs = sorted(by_county[county], key=lambda c: D[c]['name'])
            bl = md['regions'].get(lab(county), '')
            m.append('<section class="ch-sec ch-county" id="%s"><h2>%s</h2>%s<ul class="ch-grid">%s</ul></section>' % (county_slug(lab(county)), E(lab(county)), '<p class="ch-blurb">%s</p>' % E(bl) if bl else '', ''.join('<li><a href="/cities/%s/">%s</a></li>' % (c, E(D[c]['name'])) for c in cs)))
        il = intl_links()
        if il:
            m.append('<section class="ch-sec" id="beyond-the-uk"><h2>Beyond the UK</h2><p class="ch-blurb">%s</p><ul class="ch-grid">%s</ul></section>' % (E(md['intl']), ''.join('<li><a href="%s">%s</a></li>' % (p, E(t)) for p, t in il)))
        m.append('<section class="ch-sec ch-faq"><h2>Questions about our coverage</h2>%s</section>' % ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(f['q']), E(f['a'])) for f in faq))
        m.append('</div>')
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": HOST + "/"},
            {"@type": "ListItem", "position": 2, "name": "Cities & towns", "item": HOST + path}]}]
    if faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f['q'], "acceptedAnswer": {"@type": "Answer", "text": f['a']}} for f in faq]})
    return path, build_page(path, title, desc, ''.join(m), ld)

# ---------------------------------------------------------------- run
pages = [master()] + []
stats = []
for c in HUBS:
    p, h, n = hub(c)
    pages.append((p, h))
    stats.append((n, c))
stats.sort()
print('hubs', len(HUBS), 'missing copy', missing)
print('own-route links per hub: min %d median %d max %d' % (stats[0][0], stats[len(stats)//2][0], stats[-1][0]))
print('fares found for %d of %d own route links' % (sum(1 for v in FARE.values() if v), len(FARE)))
print('fewest:', ' '.join('%s:%d' % (c, n) for n, c in stats[:12]))
print('most:', ' '.join('%s:%d' % (c, n) for n, c in stats[-6:]))
clash = [p for p, _ in pages if exists(p)]
print('already exist (will be backed up and replaced):', clash[:10], len(clash))

if not APPLY:
    for p, h in pages[:2]:
        open(os.path.join(BK, 'sample-' + (p.strip('/').replace('/', '_') or 'master') + '.html'), 'w', encoding='utf-8').write(h)
    print('dry run; samples in', BK)
    sys.exit()

ts = time.strftime('%Y%m%d-%H%M%S')
own = 'www-data'
for p, h in pages:
    f = ROOT + p + 'index.html'
    os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.path.isfile(f):
        shutil.copy2(f, os.path.join(BK, p.strip('/').replace('/', '_') + '.bak-' + ts))
    open(f, 'w', encoding='utf-8').write(h)
    shutil.chown(f, own, own); shutil.chown(os.path.dirname(f), own, own)
shutil.chown(ROOT + '/cities', own, own)
print('written', len(pages))

# header link (WFC shared header) ------------------------------------------
if NAV_ANCHOR:
    n = 0
    tar = os.path.join(BK, 'header-before-%s.tgz' % ts)
    files = []
    for f in glob.glob(ROOT + '/**/*.html', recursive=True):
        if '/_retired_pages/' in f or '/cities/' in f:
            continue
        s = rd(f)
        m = re.search(r'<header id="wcc-std">.*?</header>', s, re.S)
        if m and NAV_ANCHOR in m.group(0) and '/cities/' not in m.group(0):
            files.append(f)
    if files:
        os.system('tar czf %s -P %s' % (tar, ' '.join("'%s'" % f for f in files)))
    for f in files:
        s = rd(f)
        m = re.search(r'<header id="wcc-std">.*?</header>', s, re.S)
        new = m.group(0).replace(NAV_ANCHOR, NAV_LINK + NAV_ANCHOR, 1)
        st = os.stat(f)
        open(f, 'w', encoding='utf-8').write(s[:m.start()] + new + s[m.end():])
        os.chown(f, st.st_uid, st.st_gid)
        n += 1
    print('header link added to', n, 'pages; backup', tar)

# entry links (rushxo: homepage UK section, directory, city-to-city page) --
if SITE == 'rx':
    block = '<p class="hubnav1226" id="cityhubs1226"><a href="/cities/"><strong>Browse every city hub</strong></a>: airports, cruise ports, London stations and events from %d UK cities.</p>' % len(HUBS)
    for name, marker in (('index.html', 'Across the UK: city and airport transfers'), ('all-routes.html', '<h2>Route directory</h2>'), ('city-to-city-transfers.html', '<h1>')):
        f = ROOT + '/' + name
        s = rd(f)
        if 'id="cityhubs1226"' in s:
            print(name, 'already linked'); continue
        k = s.find(marker)
        if k < 0:
            print(name, 'MARKER NOT FOUND'); continue
        e = s.find('</h' + ('1' if marker == '<h1>' else '2') + '>', k)
        if e < 0:
            print(name, 'END NOT FOUND'); continue
        e += 5
        shutil.copy2(f, os.path.join(BK, name + '.bak-' + ts))
        st = os.stat(f)
        open(f, 'w', encoding='utf-8').write(s[:e] + block + s[e:])
        os.chown(f, st.st_uid, st.st_gid)
        print(name, 'linked')

# sitemap ------------------------------------------------------------------
sm = ROOT + ('/sitemap.xml' if SITE == 'wfc' else '/sitemap-1226.xml')
s = rd(sm)
shutil.copy2(sm, os.path.join(BK, os.path.basename(sm) + '.bak-' + ts))
linked = set()
for _, h in pages:
    linked |= set(re.findall(r'href="(/[^"#?]*)"', h))
extra_add = sorted(p for p in EXTRA if p in linked)
add = ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (HOST, p, time.strftime('%Y-%m-%d')) for p in [x for x, _ in pages] + extra_add if ('<loc>%s%s</loc>' % (HOST, p)) not in s)
s = s.replace('</urlset>', add + '</urlset>')
open(sm, 'w', encoding='utf-8').write(s)
print('sitemap', os.path.basename(sm), '+%d urls' % add.count('<url>'))
