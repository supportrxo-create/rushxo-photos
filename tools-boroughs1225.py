#!/usr/bin/env python3
"""Borough interconnection for GLT: every London borough as origin to all destinations.

Destinations per borough: other boroughs, airports, ports, stations, venues, counties/cities, Kent, SE London.
Both directions. GLT only. Skips pages that already exist.
Uses same page template as mega1225 and rich10. GLT prices from fare-engine.js.
Dry run by default; --apply writes.
"""
import sys, os, re, json, glob, math, hashlib, shutil, html

APPLY = '--apply' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
COPY = json.load(open(os.path.join(HERE, 'data-mega1225-copy.json'), encoding='utf-8'))

S = dict(root='/docker/getlondontransfer/html', flat=True,
    base='https://getlondontransfer.co.uk', brand='Get London Transfer',
    tel='+442088889988', teltxt='+44 20 8888 9988', wa='442088889988',
    book='/booking.html', accent='#d4a259', bg='#0a0d18', card='#101426', card2='#122438',
    sitemap='/docker/getlondontransfer/html/sitemap.xml')

BOROUGHS = [
 ('westminster','Westminster',51.500,-0.135),('city-of-london','City of London',51.513,-0.091),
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
 ('wandsworth','Wandsworth',51.457,-0.192),('hammersmith','Hammersmith',51.492,-0.223),
 ('fulham','Fulham',51.480,-0.195),('richmond','Richmond',51.461,-0.304),
 ('kingston-upon-thames','Kingston upon Thames',51.412,-0.300),
 ('hounslow','Hounslow',51.468,-0.361),('ealing','Ealing',51.513,-0.305),
]

DEST_OTHER = [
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
 ('wembley-stadium','Wembley Stadium',51.556,-0.279,'wembley-stadium','Event venues'),
 ('the-o2-arena','The O2 Arena',51.503,0.003,'the-o2-arena','Event venues'),
 ('excel-london','ExCeL London',51.508,0.029,'excel-london','Event venues'),
 ('olympia-london','Olympia London',51.496,-0.210,'olympia-london','Event venues'),
 ('surrey','Surrey',51.236,-0.570,'surrey','Counties'),('kent','Kent',51.272,0.529,'kent','Counties'),
 ('essex','Essex',51.736,0.479,'essex','Counties'),('hampshire','Hampshire',51.063,-1.308,'hampshire','Counties'),
 ('hertfordshire','Hertfordshire',51.796,-0.078,'hertfordshire','Counties'),
 ('oxford','Oxford',51.752,-1.258,'oxford','Cities'),('cambridge','Cambridge',52.205,0.119,'cambridge','Cities'),
 ('brighton','Brighton',50.823,-0.137,'brighton','Cities'),('reading','Reading',51.455,-0.970,'reading','Cities'),
 ('guildford','Guildford',51.236,-0.570,'guildford','Cities'),('southampton','Southampton',50.903,-1.404,'southampton','Cities'),
 ('dartford','Dartford',51.447,0.215,'dartford','Kent'),('gravesend','Gravesend',51.442,0.370,'gravesend','Kent'),
 ('maidstone','Maidstone',51.272,0.522,'maidstone','Kent'),('sevenoaks','Sevenoaks',51.273,0.187,'sevenoaks','Kent'),
 ('tunbridge-wells','Tunbridge Wells',51.132,0.264,'tunbridge-wells','Kent'),
 ('rochester','Rochester',51.389,0.506,'rochester','Kent'),('chatham','Chatham',51.380,0.525,'chatham','Kent'),
 ('woolwich','Woolwich',51.490,0.067,'woolwich','SE London'),('eltham','Eltham',51.451,0.052,'eltham','SE London'),
 ('blackheath','Blackheath',51.467,0.009,'blackheath','SE London'),('peckham','Peckham',51.473,-0.070,'peckham','SE London'),
 ('bermondsey','Bermondsey',51.498,-0.064,'bermondsey','SE London'),
 ('crystal-palace','Crystal Palace',51.418,-0.076,'crystal-palace','SE London'),
 ('beckenham','Beckenham',51.409,0.025,'beckenham','SE London'),
]

fare = None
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

def glt_price(miles):
    if not fare: return None
    try:
        pr = fare.prices(miles, '', '')
        vals = {k: int(v) for k, v in pr.items() if v}
        return vals if vals else None
    except Exception: return None

def faqs(o, d, m, t, price):
    h = int(hashlib.md5((o+d+'glt-boro').encode()).hexdigest(), 16)
    qp = ["How much is a taxi from %s to %s?" % (o, d),
          "What does a %s to %s transfer cost?" % (o, d)][h % 2]
    ap = ("Fares start from \u00a3%d per car, fixed when you book." % price) if price \
         else "We quote one fixed fare per car before you book \u2014 no meter, no surge."
    qt = "How long does %s to %s take?" % (o, d)
    at = "Around %d minutes for the ~%d-mile run in normal traffic." % (t, m)
    qk = "Where will my driver meet me?"
    ak = "Door-to-door: we collect from your exact address, help with luggage, and for airport pickups we track your flight."
    return [(qp, ap), (qt, at), (qk, ak)]

def page_html(o, d, m, t, price, kind, osl, dsl, siblings, hub_url, master_url):
    ob = COPY.get(osl, {}); db = COPY.get(dsl, {})
    title = "%s to %s Taxi | Fixed %s | %s" % (o, d, ("Fares from \u00a3%d" % price) if price else "Fare", S['brand'])
    desc = "Private taxi from %s to %s%s. ~%d miles, ~%d minutes." % (
        o, d, (" from \u00a3%d" % price) if price else "", m, t)
    F = faqs(o, d, m, t, price)
    faqld = json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in F]})
    sib = ''.join('<a href="%s">%s</a>' % (u, html.escape(x)) for u, x in siblings[:4])
    wa = '<a class="b2" href="https://wa.me/%s?text=Hi%%2C%%20quote%%20for%%20%s%%20to%%20%s" target="_blank" rel="noopener">WhatsApp quote</a>' % (S['wa'], o.replace(' ','%20'), d.replace(' ','%20'))
    ptable = ''
    if price and isinstance(kind, dict):
        rows = ''.join('<tr><td>%s</td><td><b>\u00a3%d</b></td></tr>' % (html.escape(k.title()), v) for k, v in sorted(kind.items(), key=lambda x: x[1]))
        ptable = '<h2>Fixed fares</h2><table><tr><th>Vehicle</th><th>One way</th></tr>%s</table><p class="sm">Per car, not per person.</p>' % rows
    fh = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (html.escape(q), html.escape(a)) for q, a in F)
    slug = '%s-to-%s-taxi' % (osl, dsl)
    canon = S['base'] + '/' + slug + '.html'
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
<p class="sm"><a href="%s" style="color:%s">London borough routes</a> \u203a <a href="%s" style="color:%s">From %s</a> \u203a %s</p>
<h1>%s to %s Taxi</h1>
<p class="meta">~%d miles \u00b7 ~%d minutes%s</p>
<div class="chips"><span>Fixed fare</span><span>Meet &amp; greet</span><span>Flight tracking</span><span>Free waiting</span></div>
<a class="cta" href="%s">Get your fixed price</a> %s
<div class="card"><h2 style="margin-top:0">From %s</h2><p>%s</p><p class="sm">%s</p></div>
<div class="card"><h2 style="margin-top:0">To %s</h2><p>%s</p><p class="sm">%s</p></div>
%s
<h2>Good to know</h2>%s
<h2>More routes from %s</h2><p class="rel">%s</p>
</div></body></html>""" % (
        html.escape(title), html.escape(desc), canon, faqld,
        S['bg'], S['accent'], S['accent'], S['accent'], S['card'], S['accent'], S['accent'], S['accent'], S['accent'], S['card2'], S['accent'],
        S['brand'], master_url, S['accent'], hub_url, S['accent'], html.escape(o), html.escape(d),
        html.escape(o), html.escape(d), m, t,
        (' \u00b7 from <b>\u00a3%d</b>' % price) if price else '',
        S['book'], wa,
        html.escape(o), html.escape(ob.get('blurb', '')), html.escape(ob.get('tip', '')),
        html.escape(d), html.escape(db.get('blurb', '')), html.escape(db.get('tip', '')),
        ptable, fh, html.escape(o), sib)

def hubpage_html(title, intro, groups, canon, master=None):
    gs = ''
    for gt, links in groups:
        if not links: continue
        gs += '<h2>%s</h2><p class="rel">%s</p>' % (html.escape(gt), ''.join('<a href="%s">%s</a>' % (u, html.escape(x)) for u, x in links))
    up = ('<p class="sm"><a href="%s" style="color:%s">\u2190 All borough routes</a></p>' % (master, S['accent'])) if master else ''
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

# Build all dest entries from boroughs
BOROUGH_DESTS = [(sl, p, la, lo, sl, 'London boroughs') for sl, p, la, lo in BOROUGHS]
ALL_DESTS = BOROUGH_DESTS + DEST_OTHER

master_slug = 'london-borough-taxi-routes'
master_url = '/' + master_slug + '.html'
created = []
sitemap_urls = []
origin_groups = []

for osl, opretty, ola, olo in BOROUGHS:
    hub_slug = 'taxis-from-%s' % osl
    hub_url = '/' + hub_slug + '.html'
    routes = []
    bycat = {}

    for dsl, dpretty, dla, dlo, dpage, cat in ALL_DESTS:
        if osl == dpage or osl == dsl: continue
        slug_f = '%s-to-%s-taxi' % (osl, dpage)
        path_f = S['root'] + '/' + slug_f + '.html'
        if os.path.exists(path_f): continue

        m = max(1, int(round(dist_miles((ola, olo), (dla, dlo)))))
        t = mins_for(m)
        pr = glt_price(m)
        pmin = min(pr.values()) if pr else None
        routes.append((slug_f, opretty, dpretty, osl, dsl if dsl != dpage else dpage, m, t, pr, pmin, cat))
        bycat.setdefault(cat, []).append(('/' + slug_f + '.html', '%s to %s' % (opretty, dpretty)))

    # Also reverse: dest → this borough (only for non-borough dests, since borough→borough already covers both directions)
    for dsl, dpretty, dla, dlo, dpage, cat in DEST_OTHER:
        slug_r = '%s-to-%s-taxi' % (dpage, osl)
        path_r = S['root'] + '/' + slug_r + '.html'
        if os.path.exists(path_r): continue
        m = max(1, int(round(dist_miles((dla, dlo), (ola, olo)))))
        t = mins_for(m)
        pr = glt_price(m)
        pmin = min(pr.values()) if pr else None
        routes.append((slug_r, dpretty, opretty, dpage, osl, m, t, pr, pmin, 'Return to %s' % opretty))
        bycat.setdefault('Return to %s' % opretty, []).append(('/' + slug_r + '.html', '%s to %s' % (dpretty, opretty)))

    for i, (slug, oname, dname, o_sl, d_sl, m, t, pr, pmin, cat) in enumerate(routes):
        sibs = [('/' + r[0] + '.html', '%s to %s' % (r[1], r[2])) for r in routes[max(0,i-2):i] + routes[i+1:i+3]][:4]
        h = page_html(oname, dname, m, t, pmin, pr, o_sl, d_sl, sibs, hub_url, master_url)
        path = S['root'] + '/' + slug + '.html'
        if APPLY:
            open(path, 'w', encoding='utf-8').write(h)
        created.append(path)
        sitemap_urls.append(S['base'] + '/' + slug + '.html')

    if routes:
        hp = S['root'] + '/' + hub_slug + '.html'
        if not os.path.exists(hp):
            intro = 'Fixed-fare taxis from %s to airports, cruise ports, stations, other London boroughs and beyond. %s' % (
                opretty, COPY.get(osl, {}).get('blurb', ''))
            hh = hubpage_html('Taxis from %s' % opretty, intro, sorted(bycat.items()), S['base'] + hub_url, master_url)
            if APPLY:
                open(hp, 'w', encoding='utf-8').write(hh)
            created.append(hp)
            sitemap_urls.append(S['base'] + hub_url)
        origin_groups.append((hub_url, 'Taxis from %s' % opretty))

# Master hub
mp = S['root'] + '/' + master_slug + '.html'
if not os.path.exists(mp):
    mintro = 'Fixed-fare taxis between every London borough and to airports, cruise ports, stations, counties, Kent and SE London. Pick your starting borough below.'
    mh = hubpage_html('London Borough Taxi Routes', mintro, [('Pick your borough', origin_groups)], S['base'] + master_url)
    if APPLY:
        open(mp, 'w', encoding='utf-8').write(mh)
    created.append(mp)
    sitemap_urls.append(S['base'] + master_url)

# Sitemap
if APPLY and sitemap_urls:
    sm = S['sitemap']
    s = open(sm, encoding='utf-8').read()
    bak = '/root/px/sitemap-glt.bak-boro1225'
    if not os.path.exists(bak):
        shutil.copy2(sm, bak)
    add = ''.join('<url><loc>%s</loc></url>\n' % u for u in sitemap_urls if u not in s)
    if add:
        s = s.replace('</urlset>', add + '</urlset>')
        open(sm, 'w', encoding='utf-8').write(s)

if APPLY:
    open('/root/px/boro1225-created-glt.txt', 'w').write('\n'.join(created))
print('BORO1225 %s total=%d' % ('APPLIED' if APPLY else 'DRY', len(created)))
