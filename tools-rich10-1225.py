#!/usr/bin/env python3
"""Richmond-area granular route pages for GLT and HLT.

Origins: ~29 places within ~10 miles of Richmond upon Thames.
Destinations, tiered:
  A (all origins):        airports, cruise ports, mainline stations, event venues
  B (5 key origins only): London boroughs
  C (5 key origins only): counties and major cities/towns
HLT (Heathrow Licensed Taxis) gets tier A only — on-brand airport/port/station/event work.
GLT prices come from the site's own fare-engine.js via /root/pricing/fare.py; HLT pages
carry no invented prices. Distances are haversine x1.27 road factor, labelled approximate.
Per-place copy comes from data-rich10-copy.json (DeepSeek-written, reviewed).

Builds: route pages, one hub per origin, a master hub, sitemap entries, and a link from
an existing indexed page to the master hub. Dry run by default; --apply writes.
"""
import sys, os, re, json, glob, math, hashlib, shutil, html

APPLY = '--apply' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
COPY = json.load(open(os.path.join(HERE, 'data-rich10-copy.json'), encoding='utf-8'))

ORIGINS = [
 ('richmond','Richmond',51.461,-0.304),('twickenham','Twickenham',51.447,-0.337),
 ('teddington','Teddington',51.424,-0.333),('kingston-upon-thames','Kingston upon Thames',51.412,-0.300),
 ('hampton','Hampton',51.422,-0.367),('hampton-court','Hampton Court',51.403,-0.340),
 ('surbiton','Surbiton',51.394,-0.304),('new-malden','New Malden',51.405,-0.256),
 ('wimbledon','Wimbledon',51.422,-0.208),('putney','Putney',51.461,-0.216),
 ('barnes','Barnes',51.467,-0.242),('east-sheen','East Sheen',51.464,-0.268),
 ('kew','Kew',51.484,-0.288),('mortlake','Mortlake',51.470,-0.266),
 ('brentford','Brentford',51.487,-0.309),('isleworth','Isleworth',51.471,-0.336),
 ('hounslow','Hounslow',51.468,-0.361),('feltham','Feltham',51.447,-0.410),
 ('chiswick','Chiswick',51.492,-0.268),('ealing','Ealing',51.513,-0.305),
 ('acton','Acton',51.508,-0.273),('hammersmith','Hammersmith',51.492,-0.223),
 ('fulham','Fulham',51.480,-0.195),('wandsworth','Wandsworth',51.457,-0.192),
 ('sunbury-on-thames','Sunbury-on-Thames',51.418,-0.419),('walton-on-thames','Walton-on-Thames',51.387,-0.413),
 ('weybridge','Weybridge',51.372,-0.459),('esher','Esher',51.369,-0.365),
 ('staines-upon-thames','Staines-upon-Thames',51.434,-0.511),
]
KEY = {'richmond','kingston-upon-thames','twickenham','wimbledon','hounslow'}

# (copy-slug, pretty, lat, lon, page-slug, category)
DEST_A = [
 ('heathrow-airport','Heathrow Airport',51.470,-0.454,'heathrow-airport','Airports'),
 ('gatwick-airport','Gatwick Airport',51.153,-0.182,'gatwick-airport','Airports'),
 ('luton-airport','Luton Airport',51.874,-0.368,'luton-airport','Airports'),
 ('stansted-airport','Stansted Airport',51.886,0.239,'stansted-airport','Airports'),
 ('london-city-airport','London City Airport',51.505,0.055,'london-city-airport','Airports'),
 ('southend-airport','Southend Airport',51.571,0.695,'southend-airport','Airports'),
 ('southampton-cruise-port','Southampton Cruise Port',50.898,-1.411,'southampton-cruise-port','Cruise ports'),
 ('dover-cruise-port','Dover Cruise Port',51.114,1.318,'dover-cruise-port','Cruise ports'),
 ('portsmouth-international-port','Portsmouth International Port',50.812,-1.090,'portsmouth-port','Cruise ports'),
 ('tilbury-cruise-terminal','Tilbury Cruise Terminal',51.462,0.364,'tilbury-cruise-terminal','Cruise ports'),
 ('harwich-international-port','Harwich International Port',51.948,1.255,'harwich-port','Cruise ports'),
 ('kings-cross-station','Kings Cross Station',51.531,-0.124,'kings-cross-station','Stations'),
 ('st-pancras-international','St Pancras International',51.531,-0.126,'st-pancras-international','Stations'),
 ('paddington-station','Paddington Station',51.516,-0.177,'paddington-station','Stations'),
 ('waterloo-station','Waterloo Station',51.503,-0.113,'waterloo-station','Stations'),
 ('victoria-station','Victoria Station',51.495,-0.144,'victoria-station','Stations'),
 ('euston-station','Euston Station',51.528,-0.133,'euston-station','Stations'),
 ('liverpool-street-station','Liverpool Street Station',51.518,-0.081,'liverpool-street-station','Stations'),
 ('clapham-junction-station','Clapham Junction',51.464,-0.170,'clapham-junction','Stations'),
 ('wembley-stadium','Wembley Stadium',51.556,-0.279,'wembley-stadium','Event venues'),
 ('twickenham-stadium','Twickenham Stadium',51.456,-0.341,'twickenham-stadium','Event venues'),
 ('the-o2-arena','The O2 Arena',51.503,0.003,'the-o2-arena','Event venues'),
 ('excel-london','ExCeL London',51.508,0.029,'excel-london','Event venues'),
 ('olympia-london','Olympia London',51.496,-0.210,'olympia-london','Event venues'),
 ('wimbledon-aeltc','Wimbledon AELTC',51.434,-0.214,'wimbledon-tennis','Event venues'),
 ('ascot-racecourse','Ascot Racecourse',51.411,-0.679,'ascot-racecourse','Event venues'),
 ('sandown-park-racecourse','Sandown Park Racecourse',51.374,-0.363,'sandown-park','Event venues'),
 ('hampton-court-palace','Hampton Court Palace',51.403,-0.337,'hampton-court-palace','Event venues'),
]
DEST_B = [(s,p,la,lo,s,'London boroughs') for s,p,la,lo in [
 ('westminster','Westminster',51.500,-0.135),('city-of-london','the City of London',51.513,-0.091),
 ('camden','Camden',51.541,-0.143),('islington','Islington',51.538,-0.103),
 ('hackney','Hackney',51.545,-0.055),('tower-hamlets','Tower Hamlets',51.515,-0.035),
 ('greenwich','Greenwich',51.482,0.005),('lewisham','Lewisham',51.462,-0.010),
 ('southwark','Southwark',51.503,-0.087),('lambeth','Lambeth',51.460,-0.116),
 ('kensington-and-chelsea','Kensington and Chelsea',51.499,-0.194),('merton','Merton',51.410,-0.188),
 ('sutton','Sutton',51.361,-0.194),('croydon','Croydon',51.372,-0.098),
 ('bromley','Bromley',51.406,0.013),('bexley','Bexley',51.441,0.150),
 ('newham','Newham',51.525,0.035),('redbridge','Redbridge',51.576,0.045),
 ('waltham-forest','Waltham Forest',51.590,-0.012),('haringey','Haringey',51.587,-0.110),
 ('enfield','Enfield',51.654,-0.081),('barnet','Barnet',51.653,-0.200),
 ('harrow','Harrow',51.580,-0.342),('brent','Brent',51.558,-0.282),
 ('hillingdon','Hillingdon',51.535,-0.448),('havering','Havering',51.577,0.212),
 ('barking-and-dagenham','Barking and Dagenham',51.536,0.081),
]]
DEST_C = [(s,p,la,lo,s,cat) for s,p,la,lo,cat in [
 ('surrey','Surrey',51.236,-0.570,'Counties'),('kent','Kent',51.272,0.529,'Counties'),
 ('essex','Essex',51.736,0.479,'Counties'),('hampshire','Hampshire',51.063,-1.308,'Counties'),
 ('berkshire','Berkshire',51.455,-0.970,'Counties'),('buckinghamshire','Buckinghamshire',51.816,-0.813,'Counties'),
 ('hertfordshire','Hertfordshire',51.796,-0.078,'Counties'),('oxfordshire','Oxfordshire',51.752,-1.258,'Counties'),
 ('west-sussex','West Sussex',50.837,-0.779,'Counties'),('east-sussex','East Sussex',50.874,0.009,'Counties'),
 ('oxford','Oxford',51.752,-1.258,'Cities and towns'),('cambridge','Cambridge',52.205,0.119,'Cities and towns'),
 ('brighton','Brighton',50.823,-0.137,'Cities and towns'),('bath','Bath',51.381,-2.359,'Cities and towns'),
 ('bristol','Bristol',51.454,-2.588,'Cities and towns'),('birmingham','Birmingham',52.479,-1.902,'Cities and towns'),
 ('reading','Reading',51.455,-0.970,'Cities and towns'),('guildford','Guildford',51.236,-0.570,'Cities and towns'),
 ('winchester','Winchester',51.063,-1.308,'Cities and towns'),('canterbury','Canterbury',51.280,1.078,'Cities and towns'),
 ('southampton','Southampton',50.903,-1.404,'Cities and towns'),('portsmouth','Portsmouth',50.798,-1.091,'Cities and towns'),
 ('bournemouth','Bournemouth',50.720,-1.879,'Cities and towns'),('milton-keynes','Milton Keynes',52.040,-0.759,'Cities and towns'),
 ('windsor','Windsor',51.483,-0.604,'Cities and towns'),('st-albans','St Albans',51.753,-0.339,'Cities and towns'),
]]

SITES = {
 'glt': dict(root='/docker/getlondontransfer/html', flat=True,
     base='https://getlondontransfer.co.uk', brand='Get London Transfer',
     tel='+442088889988', teltxt='+44 20 8888 9988', wa='442088889988',
     book='/booking.html', accent='#d4a259', bg='#0a0d18', card='#101426', card2='#122438',
     sitemap='/docker/getlondontransfer/html/sitemap.xml',
     linkfrom='/docker/getlondontransfer/html/areas-we-cover.html'),
 'hlt': dict(root='/docker/heathrowlicensedtaxis/html', flat=False,
     base='https://heathrowlicensedtaxis.co.uk', brand='Heathrow Licensed Taxis',
     tel='+442036678510', teltxt='020 3667 8510', wa=None,
     book='/booking/', accent='#e0b15c', bg='#0b0f14', card='#121820', card2='#18202b',
     sitemap='/docker/heathrowlicensedtaxis/html/sitemap.xml',
     linkfrom='/docker/heathrowlicensedtaxis/html/heathrow-airport-taxis/index.html'),
}

fare = None
if APPLY or True:
    try:
        sys.path.insert(0, '/root/pricing')
        import fare as _f
        _f.use('/docker/getlondontransfer/html/fare-engine.js')
        fare = _f
    except Exception as e:
        print('fare engine unavailable:', e)

def dist_miles(a, b):
    R = 3958.8
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*R*math.asin(math.sqrt(h)) * 1.27

def mins_for(m):
    v = 16 if m < 8 else 22 if m < 18 else 32 if m < 45 else 48 if m < 90 else 56
    return int(round(m/v*60/5))*5 or 5

def glt_price(miles, pu, dr):
    if not fare: return None
    try:
        pr = fare.prices(miles, pu, dr)
        vals = {k: int(v) for k, v in pr.items() if v}
        return vals if vals else None
    except Exception:
        return None

def faqs(o, d, m, t, price, site):
    h = int(hashlib.md5((o+d+site).encode()).hexdigest(), 16)
    qp = ["How much is a taxi from %s to %s?" % (o, d),
          "What does a %s to %s transfer cost?" % (o, d),
          "What is the fare from %s to %s?" % (o, d)][h % 3]
    ap = ("Fares start from \u00a3%d per car (not per person), fixed when you book \u2014 no meter and no surge." % price) if price \
         else "We quote one fixed fare per car before you book \u2014 no meter, no surge and nothing added on the day."
    qt = ["How long does %s to %s take?" % (o, d),
          "What is the journey time from %s to %s?" % (o, d)][h % 2]
    at = "Around %d minutes for the ~%d-mile run in normal traffic; allow extra at peak times. Your driver plans the pickup around live conditions." % (t, m)
    qk = ["Where will my driver meet me?",
          "How does pickup work on this route?"][(h >> 2) % 2]
    ak = "Door-to-door: we collect from your exact address, help with luggage, and for airport and port pickups we track your flight or ship and wait with a name board."
    return [(qp, ap), (qt, at), (qk, ak)]

def page(site, S, o, d, m, t, price, kind, osl, dsl, siblings, hub):
    ob = COPY.get(osl, {}); db = COPY.get(dsl, {})
    title = "%s to %s Taxi | Fixed %s | %s" % (o, d, ("Fares from \u00a3%d" % price) if price else "Fare, Meet & Greet", S['brand'])
    desc = "Private taxi from %s to %s%s. ~%d miles, around %d minutes door to door. Flight and ship tracking, meet and greet, card payments." % (
        o, d, (" from \u00a3%d per car" % price) if price else " at a fixed pre-agreed fare", m, t)
    F = faqs(o, d, m, t, price, site)
    faqld = json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in F]})
    sib = ''.join('<a href="%s">%s</a>' % (u, html.escape(x)) for u, x in siblings)
    wa = ('<a class="b2" href="https://wa.me/%s?text=Hi%%2C%%20I%%27d%%20like%%20a%%20fixed%%20quote%%20for%%20%s%%20to%%20%s" target="_blank" rel="noopener">WhatsApp quote</a>'
          % (S['wa'], o.replace(' ', '%20'), d.replace(' ', '%20'))) if S['wa'] else \
         ('<a class="b2" href="tel:%s">Call %s</a>' % (S['tel'], S['teltxt']))
    ptable = ''
    if price and isinstance(kind, dict):
        rows = ''.join('<tr><td>%s</td><td><b>\u00a3%d</b></td></tr>' % (html.escape(k.title()), v) for k, v in sorted(kind.items(), key=lambda x: x[1]))
        ptable = '<h2>Fixed fares on this route</h2><table><tr><th>Vehicle</th><th>One way</th></tr>%s</table><p class="sm">Per car, not per person. Return journeys are discounted against two singles \u2014 ask when booking.</p>' % rows
    fh = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (html.escape(q), html.escape(a)) for q, a in F)
    return """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">
<script type="application/ld+json">%s</script>
<style>body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:%s;color:#eef2f7;line-height:1.55}
.wrap{max-width:900px;margin:0 auto;padding:1.3rem}
header{padding:.9rem 1.3rem;border-bottom:1px solid #243048}header a{color:%s;font-weight:800;text-decoration:none;font-size:1.05rem}
h1{color:#fff;font-size:1.55rem;margin:.9rem 0 .3rem}h2{color:%s;font-size:1.12rem;margin:1.5rem 0 .4rem}
.meta{color:#b9c6dd;font-weight:600}
.chips{display:flex;flex-wrap:wrap;gap:.45rem;margin:.8rem 0}.chips span{border:1px dashed %s;border-radius:999px;padding:.32rem .75rem;font-size:.82rem;color:#ead9ae}
.card{background:%s;border-radius:14px;padding:1rem 1.2rem;margin:.9rem 0}
table{width:100%%;border-collapse:collapse}td,th{padding:.5rem .6rem;border-bottom:1px solid #243048;text-align:left}th{color:%s}
.cta{display:inline-block;margin:.5rem .5rem .2rem 0;padding:.75rem 1.35rem;border-radius:999px;background:%s;color:#101418;font-weight:800;text-decoration:none}
.b2{display:inline-block;margin:.5rem 0 .2rem;padding:.75rem 1.35rem;border-radius:999px;border:2px solid %s;color:%s;font-weight:700;text-decoration:none}
details{background:%s;border-radius:10px;margin:.45rem 0;padding:.55rem .9rem}summary{cursor:pointer;font-weight:700}
.rel a{display:inline-block;margin:.25rem .6rem .25rem 0;color:%s}.sm{font-size:.82rem;color:#9fb0c8}</style></head><body>
<header><a href="/">%s</a></header><div class="wrap">
<p class="sm"><a href="%s" style="color:%s">Richmond-area routes</a> \u203a <a href="%s" style="color:%s">Taxis from %s</a> \u203a %s</p>
<h1>%s to %s Taxi</h1>
<p class="meta">~%d miles \u00b7 around %d minutes door to door (traffic dependent)%s</p>
<div class="chips"><span>Fixed fare \u2014 no surge</span><span>Meet &amp; greet</span><span>Flight &amp; ship tracking</span><span>60-min free airport waiting</span><span>Card payments &amp; VAT receipts</span></div>
<a class="cta" href="%s">Get your fixed price</a> %s
<div class="card"><h2 style="margin-top:0">Picking up in %s</h2><p>%s</p><p class="sm">%s</p></div>
<div class="card"><h2 style="margin-top:0">Arriving at %s</h2><p>%s</p><p class="sm">Driver tip: %s</p></div>
%s
<h2>Good to know</h2>%s
<h2>More routes from %s</h2><p class="rel">%s</p>
<p class="sm">Distances and times are estimates for planning; your exact fixed fare and timings are confirmed when you book.</p>
</div></body></html>""" % (
        html.escape(title), html.escape(desc), S['base'] + hub['self'], faqld,
        S['bg'], S['accent'], S['accent'], S['accent'], S['card'], S['accent'], S['accent'], S['accent'], S['accent'], S['card2'], S['accent'],
        S['brand'], hub['master'], S['accent'], hub['origin'], S['accent'], html.escape(o), html.escape(d),
        html.escape(o), html.escape(d), m, t,
        (' \u00b7 fixed fares from <b>\u00a3%d</b> per car' % price) if price else '',
        S['book'], wa,
        html.escape(o), html.escape(ob.get('blurb', '')), html.escape(ob.get('tip', '')),
        html.escape(d), html.escape(db.get('blurb', '')), html.escape(db.get('tip', '')),
        ptable, fh, html.escape(o), sib)

def hubpage(S, title, intro, groups, canon, master=None):
    gs = ''
    for gt, links in groups:
        if not links: continue
        gs += '<h2>%s</h2><p class="rel">%s</p>' % (html.escape(gt), ''.join('<a href="%s">%s</a>' % (u, html.escape(x)) for u, x in links))
    up = ('<p class="sm"><a href="%s" style="color:%s">\u2190 All Richmond-area routes</a></p>' % (master, S['accent'])) if master else ''
    return """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s | %s</title><meta name="description" content="%s"><link rel="canonical" href="%s">
<style>body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:%s;color:#eef2f7;line-height:1.6}
.wrap{max-width:960px;margin:0 auto;padding:1.3rem}header{padding:.9rem 1.3rem;border-bottom:1px solid #243048}
header a{color:%s;font-weight:800;text-decoration:none}h1{color:#fff;font-size:1.5rem}h2{color:%s;font-size:1.05rem;margin:1.3rem 0 .3rem}
.rel a{display:inline-block;margin:.22rem .55rem .22rem 0;color:%s;font-size:.93rem}.sm{font-size:.82rem;color:#9fb0c8}
.cta{display:inline-block;margin:.6rem 0;padding:.75rem 1.35rem;border-radius:999px;background:%s;color:#101418;font-weight:800;text-decoration:none}</style>
</head><body><header><a href="/">%s</a></header><div class="wrap">%s<h1>%s</h1><p>%s</p><a class="cta" href="%s">Get a fixed price</a>%s</div></body></html>""" % (
        html.escape(title), S['brand'], html.escape(intro[:150]), canon, S['bg'], S['accent'], S['accent'], S['accent'], S['accent'],
        S['brand'], up, html.escape(title), html.escape(intro), S['book'], gs)

def url_for(S, slug):
    return ('/%s.html' % slug) if S['flat'] else ('/%s/' % slug)

def exists_pair(S, osl, dpage):
    pat = (S['root'] + '/%s-to-%s*' % (osl, dpage.split('-')[0]))
    g = glob.glob(S['root'] + '/%s-to-%s*' % (osl, dpage))
    return bool(g)

created = {}
sitemap_add = {}
for site, S in SITES.items():
    created[site] = []
    sitemap_add[site] = []
    master_slug = 'richmond-area-taxi' if S['flat'] else 'richmond-area-taxis'
    master_url = url_for(S, master_slug)
    origin_groups = []
    for osl, opretty, ola, olo in ORIGINS:
        dests = list(DEST_A)
        if S['flat'] and osl in KEY:
            dests += DEST_B + DEST_C
        hub_slug = 'taxis-from-%s' % osl
        hub_url = url_for(S, hub_slug)
        routes = []
        bycat = {}
        for dsl, dpretty, dla, dlo, dpage, cat in dests:
            if osl == dsl or (osl == 'hampton-court' and dpage == 'hampton-court-palace') or (osl == 'twickenham' and dpage == 'twickenham-stadium') or (osl == 'wimbledon' and dpage == 'wimbledon-tennis'):
                continue
            slug = '%s-to-%s-taxi' % (osl, dpage)
            path = S['root'] + ('/%s.html' % slug if S['flat'] else '/%s/index.html' % slug)
            if exists_pair(S, osl, dpage):
                continue
            m = max(1, int(round(dist_miles((ola, olo), (dla, dlo)))))
            t = mins_for(m)
            pr = glt_price(m, opretty, dpretty) if site == 'glt' else None
            pmin = min(pr.values()) if pr else None
            routes.append((slug, path, dpretty, dsl, dpage, m, t, pr, pmin, cat))
            bycat.setdefault(cat, []).append((url_for(S, slug), '%s to %s' % (opretty, dpretty)))
        # write route pages with sibling links
        for i, (slug, path, dpretty, dsl, dpage, m, t, pr, pmin, cat) in enumerate(routes):
            sibs = [(url_for(S, s2), '%s to %s' % (opretty, d2)) for s2, _, d2, *_ in
                    (routes[(i+1) % len(routes)], routes[(i+2) % len(routes)], routes[(i+3) % len(routes)], routes[(i+5) % len(routes)])] if len(routes) > 5 else []
            hub = {'self': url_for(S, slug), 'origin': hub_url, 'master': master_url}
            htmlout = page(site, S, opretty, dpretty, m, t, pmin, pr, osl, dsl, sibs, hub)
            if APPLY:
                if not S['flat']:
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, 'w', encoding='utf-8').write(htmlout)
            created[site].append(path)
            sitemap_add[site].append(S['base'] + url_for(S, slug))
        # origin hub
        if routes:
            hp = S['root'] + ('/%s.html' % hub_slug if S['flat'] else '/%s/index.html' % hub_slug)
            intro = ('Fixed-fare private taxis from %s: airports, cruise ports, London terminals and event venues, '
                     'all door to door with meet and greet. %s' % (opretty, COPY.get(osl, {}).get('blurb', '')))
            hh = hubpage(S, 'Taxis from %s' % opretty, intro, sorted(bycat.items()), S['base'] + hub_url, master_url)
            if APPLY:
                if not S['flat']:
                    os.makedirs(os.path.dirname(hp), exist_ok=True)
                open(hp, 'w', encoding='utf-8').write(hh)
            created[site].append(hp)
            sitemap_add[site].append(S['base'] + hub_url)
            origin_groups.append((url_for(S, hub_slug), 'Taxis from %s' % opretty))
    # master hub
    mp = S['root'] + ('/%s.html' % master_slug if S['flat'] else '/%s/index.html' % master_slug)
    mintro = ('Door-to-door fixed-fare taxis across the Richmond area \u2014 Richmond, Twickenham, Kingston, Wimbledon, Hounslow and every '
              'town within ten miles \u2014 to London airports, cruise ports, mainline stations, event venues, boroughs and beyond. Pick your pickup area below.')
    mh = hubpage(S, 'Richmond-Area Taxi Routes', mintro, [('Pick-up areas', origin_groups)], S['base'] + master_url)
    if APPLY:
        if not S['flat']:
            os.makedirs(os.path.dirname(mp), exist_ok=True)
        open(mp, 'w', encoding='utf-8').write(mh)
    created[site].append(mp)
    sitemap_add[site].append(S['base'] + master_url)
    # sitemap + hub link from an indexed page
    if APPLY:
        sm = S['sitemap']
        s = open(sm, encoding='utf-8').read()
        shutil.copy2(sm, '/root/px/sitemap-%s.bak-rich10' % site)
        add = ''.join('<url><loc>%s</loc></url>\n' % u for u in sitemap_add[site] if u not in s)
        s = s.replace('</urlset>', add + '</urlset>')
        open(sm, 'w', encoding='utf-8').write(s)
        lf = S['linkfrom']
        if os.path.exists(lf):
            s = open(lf, encoding='utf-8', errors='replace').read()
            if master_url not in s and '</body>' in s:
                shutil.copy2(lf, '/root/px/linkfrom-%s.bak-rich10' % site)
                i = s.rfind('</body>')
                s = s[:i] + ('<p style="max-width:900px;margin:1.2rem auto;text-align:center"><a href="%s" style="color:%s;font-weight:700">Taxis across the Richmond area \u2014 all routes \u2192</a></p>' % (master_url, S['accent'])) + s[i:]
                open(lf, 'w', encoding='utf-8').write(s)
    print(site, 'pages:', len(created[site]), 'sample:', created[site][:2])
if APPLY:
    for site in created:
        open('/root/px/rich10-created-%s.txt' % site, 'w').write('\n'.join(created[site]))
print('RICH10 %s total=%d' % ('APPLIED' if APPLY else 'DRY', sum(len(v) for v in created.values())))
