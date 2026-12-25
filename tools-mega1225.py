#!/usr/bin/env python3
"""Mega route-page builder: reverse Richmond + Luton area + Gatwick area + Kent/SE London granular.

Covers:
  1. Richmond reverse directions (dest→origin) for GLT + HLT
  2. Luton area 10mi origins, both directions, for lutontaxi247 + lutontaxitransfers
  3. Gatwick area 10mi origins, both directions, for gatwick-airporttaxis
  4. Kent granular + SE London granular destinations across all sites
  5. GLT prices from fare-engine.js; all others carry no prices (no fare engine)

Dry run by default; --apply writes.
"""
import sys, os, re, json, glob, math, hashlib, shutil, html

APPLY = '--apply' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
COPY = json.load(open(os.path.join(HERE, 'data-mega1225-copy.json'), encoding='utf-8'))

# ── SITES ──────────────────────────────────────────────────────────────
SITES = {
 'glt': dict(root='/docker/getlondontransfer/html', flat=True,
     base='https://getlondontransfer.co.uk', brand='Get London Transfer',
     tel='+442088889988', teltxt='+44 20 8888 9988', wa='442088889988',
     book='/booking.html', accent='#d4a259', bg='#0a0d18', card='#101426', card2='#122438',
     sitemap='/docker/getlondontransfer/html/sitemap.xml',
     linkfrom='/docker/getlondontransfer/html/areas-we-cover.html',
     has_fare=True, areas=['richmond']),
 'hlt': dict(root='/docker/heathrowlicensedtaxis/html', flat=False,
     base='https://heathrowlicensedtaxis.co.uk', brand='Heathrow Licensed Taxis',
     tel='+442036678510', teltxt='020 3667 8510', wa=None,
     book='/booking/', accent='#e0b15c', bg='#0b0f14', card='#121820', card2='#18202b',
     sitemap='/docker/heathrowlicensedtaxis/html/sitemap.xml',
     linkfrom='/docker/heathrowlicensedtaxis/html/heathrow-airport-taxis/index.html',
     has_fare=False, areas=['richmond']),
 'lt247': dict(root='/docker/lutontaxi247/html', flat=False,
     base='https://lutontaxi247.com', brand='Luton Taxi 247',
     tel='+441234639882', teltxt='01234 639882', wa=None,
     book='/booking.html', accent='#f0c040', bg='#0c1018', card='#131a24', card2='#1a2230',
     sitemap='/docker/lutontaxi247/html/sitemap.xml',
     linkfrom=None,
     has_fare=False, areas=['luton']),
 'ltt': dict(root='/docker/lutontaxitransfers/html', flat=False,
     base='https://lutontaxitransfers.co.uk', brand='Luton Taxi Transfers',
     tel=None, teltxt=None, wa=None,
     book='/booking', accent='#e8b830', bg='#0b0e16', card='#111822', card2='#182030',
     sitemap='/docker/lutontaxitransfers/html/sitemap.xml',
     linkfrom=None,
     has_fare=False, areas=['luton']),
 'gat': dict(root='/docker/gatwick-airporttaxis/site', flat=False,
     base='https://gatwick-airporttaxis.com', brand='Gatwick Airport Taxis',
     tel='+441737301428', teltxt='01737 301428', wa='441737301428',
     book='/booking/', accent='#4da6ff', bg='#0a0e18', card='#101828', card2='#142030',
     sitemap='/docker/gatwick-airporttaxis/site/sitemap.xml',
     linkfrom=None,
     has_fare=False, areas=['gatwick']),
}

# ── ORIGINS BY AREA ────────────────────────────────────────────────────
RICHMOND_ORIGINS = [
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

LUTON_ORIGINS = [
 ('luton','Luton',51.878,-0.420),('dunstable','Dunstable',51.886,-0.521),
 ('harpenden','Harpenden',51.812,-0.353),('hitchin','Hitchin',51.947,-0.283),
 ('letchworth','Letchworth',51.979,-0.230),('stevenage','Stevenage',51.902,-0.202),
 ('welwyn-garden-city','Welwyn Garden City',51.802,-0.199),
 ('hemel-hempstead','Hemel Hempstead',51.753,-0.473),
 ('leighton-buzzard','Leighton Buzzard',51.916,-0.661),
 ('ampthill','Ampthill',52.028,-0.492),('flitwick','Flitwick',52.003,-0.497),
 ('berkhamsted','Berkhamsted',51.760,-0.564),('hatfield','Hatfield',51.764,-0.228),
 ('potters-bar','Potters Bar',51.693,-0.172),('watford','Watford',51.657,-0.397),
 ('bushey','Bushey',51.643,-0.364),('bedford','Bedford',52.136,-0.467),
 ('st-albans','St Albans',51.753,-0.339),
]

GATWICK_ORIGINS = [
 ('crawley','Crawley',51.109,-0.187),('horley','Horley',51.174,-0.167),
 ('redhill','Redhill',51.240,-0.170),('reigate','Reigate',51.237,-0.206),
 ('east-grinstead','East Grinstead',51.126,-0.010),
 ('haywards-heath','Haywards Heath',51.005,-0.103),
 ('horsham','Horsham',51.063,-0.329),('dorking','Dorking',51.233,-0.332),
 ('oxted','Oxted',51.260,-0.005),('caterham','Caterham',51.284,-0.079),
 ('godstone','Godstone',51.246,-0.065),('lingfield','Lingfield',51.178,0.011),
 ('burgess-hill','Burgess Hill',50.954,-0.128),('copthorne','Copthorne',51.138,-0.098),
]

AREAS = {
    'richmond': RICHMOND_ORIGINS,
    'luton': LUTON_ORIGINS,
    'gatwick': GATWICK_ORIGINS,
}

# ── DESTINATIONS ───────────────────────────────────────────────────────
# (copy-slug, pretty, lat, lon, page-slug, category)
DEST_AIRPORTS = [
 ('heathrow-airport','Heathrow Airport',51.470,-0.454,'heathrow-airport','Airports'),
 ('gatwick-airport','Gatwick Airport',51.153,-0.182,'gatwick-airport','Airports'),
 ('luton-airport','Luton Airport',51.874,-0.368,'luton-airport','Airports'),
 ('stansted-airport','Stansted Airport',51.886,0.239,'stansted-airport','Airports'),
 ('london-city-airport','London City Airport',51.505,0.055,'london-city-airport','Airports'),
 ('southend-airport','Southend Airport',51.571,0.695,'southend-airport','Airports'),
]
DEST_PORTS = [
 ('southampton-cruise-port','Southampton Cruise Port',50.898,-1.411,'southampton-cruise-port','Cruise ports'),
 ('dover-cruise-port','Dover Cruise Port',51.114,1.318,'dover-cruise-port','Cruise ports'),
 ('portsmouth-international-port','Portsmouth International Port',50.812,-1.090,'portsmouth-port','Cruise ports'),
 ('tilbury-cruise-terminal','Tilbury Cruise Terminal',51.462,0.364,'tilbury-cruise-terminal','Cruise ports'),
 ('harwich-international-port','Harwich International Port',51.948,1.255,'harwich-port','Cruise ports'),
]
DEST_STATIONS = [
 ('kings-cross-station','Kings Cross Station',51.531,-0.124,'kings-cross-station','Stations'),
 ('st-pancras-international','St Pancras International',51.531,-0.126,'st-pancras-international','Stations'),
 ('paddington-station','Paddington Station',51.516,-0.177,'paddington-station','Stations'),
 ('waterloo-station','Waterloo Station',51.503,-0.113,'waterloo-station','Stations'),
 ('victoria-station','Victoria Station',51.495,-0.144,'victoria-station','Stations'),
 ('euston-station','Euston Station',51.528,-0.133,'euston-station','Stations'),
 ('liverpool-street-station','Liverpool Street Station',51.518,-0.081,'liverpool-street-station','Stations'),
 ('clapham-junction-station','Clapham Junction',51.464,-0.170,'clapham-junction','Stations'),
]
DEST_VENUES = [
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
DEST_BOROUGHS = [(s,p,la,lo,s,'London boroughs') for s,p,la,lo in [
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
DEST_COUNTIES = [(s,p,la,lo,s,cat) for s,p,la,lo,cat in [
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
DEST_KENT = [(s,p,la,lo,s,'Kent') for s,p,la,lo in [
 ('dartford','Dartford',51.447,0.215),('gravesend','Gravesend',51.442,0.370),
 ('maidstone','Maidstone',51.272,0.522),('folkestone','Folkestone',51.081,1.166),
 ('ashford-kent','Ashford',51.146,0.876),('tonbridge','Tonbridge',51.195,0.274),
 ('tunbridge-wells','Tunbridge Wells',51.132,0.264),('sevenoaks','Sevenoaks',51.273,0.187),
 ('rochester','Rochester',51.389,0.506),('chatham','Chatham',51.380,0.525),
 ('gillingham-kent','Gillingham',51.386,0.549),('margate','Margate',51.381,1.387),
 ('ramsgate','Ramsgate',51.336,1.416),('deal','Deal',51.224,1.401),
 ('whitstable','Whitstable',51.361,1.025),('faversham','Faversham',51.315,0.890),
 ('sittingbourne','Sittingbourne',51.340,0.735),('swanley','Swanley',51.397,0.175),
 ('orpington','Orpington',51.374,0.099),
]]
DEST_SE_LONDON = [(s,p,la,lo,s,'SE London') for s,p,la,lo in [
 ('woolwich','Woolwich',51.490,0.067),('eltham','Eltham',51.451,0.052),
 ('blackheath','Blackheath',51.467,0.009),('catford','Catford',51.445,-0.021),
 ('deptford','Deptford',51.474,-0.026),('peckham','Peckham',51.473,-0.070),
 ('camberwell','Camberwell',51.474,-0.093),('bermondsey','Bermondsey',51.498,-0.064),
 ('new-cross','New Cross',51.475,-0.033),('brockley','Brockley',51.465,-0.037),
 ('forest-hill','Forest Hill',51.440,-0.053),('sydenham','Sydenham',51.428,-0.055),
 ('crystal-palace','Crystal Palace',51.418,-0.076),('beckenham','Beckenham',51.409,0.025),
 ('chislehurst','Chislehurst',51.417,0.069),('thamesmead','Thamesmead',51.502,0.117),
 ('abbey-wood','Abbey Wood',51.491,0.120),('plumstead','Plumstead',51.490,0.088),
]]

# Tier-A: airports+ports+stations+venues (all sites, all origins)
TIER_A = DEST_AIRPORTS + DEST_PORTS + DEST_STATIONS + DEST_VENUES
# Tier-B: boroughs+counties (all sites, all origins for Luton/Gatwick; key origins for Richmond)
TIER_B = DEST_BOROUGHS + DEST_COUNTIES
# Tier-K: Kent+SE London granular (all sites, all origins)
TIER_K = DEST_KENT + DEST_SE_LONDON

RICHMOND_KEY = {'richmond','kingston-upon-thames','twickenham','wimbledon','hounslow'}

# ── FARE ENGINE (GLT only) ─────────────────────────────────────────────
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
    at = "Around %d minutes for the ~%d-mile run in normal traffic; allow extra at peak times." % (t, m)
    qk = ["Where will my driver meet me?",
          "How does pickup work on this route?"][(h >> 2) % 2]
    ak = "Door-to-door: we collect from your exact address, help with luggage, and for airport and port pickups we track your flight or ship and wait with a name board."
    return [(qp, ap), (qt, at), (qk, ak)]

def url_for(S, slug):
    return ('/%s.html' % slug) if S['flat'] else ('/%s/' % slug)

def path_for(S, slug):
    return S['root'] + ('/%s.html' % slug if S['flat'] else '/%s/index.html' % slug)

def page_exists(S, slug):
    p = path_for(S, slug)
    return os.path.exists(p) or bool(glob.glob(S['root'] + '/%s*' % slug))

def page_html(site, S, o, d, m, t, price, kind, osl, dsl, siblings, hub, area_label, area_hub):
    ob = COPY.get(osl, {}); db = COPY.get(dsl, {})
    title = "%s to %s Taxi | Fixed %s | %s" % (o, d, ("Fares from \u00a3%d" % price) if price else "Fare, Meet & Greet", S['brand'])
    desc = "Private taxi from %s to %s%s. ~%d miles, around %d minutes door to door. Flight and ship tracking, meet and greet, card payments." % (
        o, d, (" from \u00a3%d per car" % price) if price else " at a fixed pre-agreed fare", m, t)
    F = faqs(o, d, m, t, price, site)
    faqld = json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in F]})
    sib = ''.join('<a href="%s">%s</a>' % (u, html.escape(x)) for u, x in siblings[:4])
    if S.get('wa'):
        wa = '<a class="b2" href="https://wa.me/%s?text=Hi%%2C%%20I%%27d%%20like%%20a%%20fixed%%20quote%%20for%%20%s%%20to%%20%s" target="_blank" rel="noopener">WhatsApp quote</a>' % (S['wa'], o.replace(' ','%20'), d.replace(' ','%20'))
    elif S.get('tel'):
        wa = '<a class="b2" href="tel:%s">Call %s</a>' % (S['tel'], S['teltxt'])
    else:
        wa = ''
    ptable = ''
    if price and isinstance(kind, dict):
        rows = ''.join('<tr><td>%s</td><td><b>\u00a3%d</b></td></tr>' % (html.escape(k.title()), v) for k, v in sorted(kind.items(), key=lambda x: x[1]))
        ptable = '<h2>Fixed fares on this route</h2><table><tr><th>Vehicle</th><th>One way</th></tr>%s</table><p class="sm">Per car, not per person.</p>' % rows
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
<p class="sm"><a href="%s" style="color:%s">%s routes</a> \u203a <a href="%s" style="color:%s">Taxis from %s</a> \u203a %s</p>
<h1>%s to %s Taxi</h1>
<p class="meta">~%d miles \u00b7 around %d minutes door to door%s</p>
<div class="chips"><span>Fixed fare \u2014 no surge</span><span>Meet &amp; greet</span><span>Flight &amp; ship tracking</span><span>60-min free airport waiting</span></div>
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
        S['brand'], area_hub, S['accent'], html.escape(area_label), hub['origin'], S['accent'], html.escape(o), html.escape(d),
        html.escape(o), html.escape(d), m, t,
        (' \u00b7 fixed fares from <b>\u00a3%d</b> per car' % price) if price else '',
        S['book'], wa,
        html.escape(o), html.escape(ob.get('blurb', '')), html.escape(ob.get('tip', '')),
        html.escape(d), html.escape(db.get('blurb', '')), html.escape(db.get('tip', '')),
        ptable, fh, html.escape(o), sib)

def hubpage(S, title, intro, groups, canon, master=None, area_label=''):
    gs = ''
    for gt, links in groups:
        if not links: continue
        gs += '<h2>%s</h2><p class="rel">%s</p>' % (html.escape(gt), ''.join('<a href="%s">%s</a>' % (u, html.escape(x)) for u, x in links))
    up = ('<p class="sm"><a href="%s" style="color:%s">\u2190 All %s routes</a></p>' % (master, S['accent'], html.escape(area_label))) if master else ''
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

# ── SELF-PAIR / NEAR-DUPLICATE SKIP ────────────────────────────────────
def should_skip(osl, dpage):
    if osl == dpage: return True
    # Skip when origin IS the destination (e.g. hampton-court → hampton-court-palace)
    pairs = [('hampton-court','hampton-court-palace'),('twickenham','twickenham-stadium'),
             ('wimbledon','wimbledon-tennis'),('luton','luton-airport'),
             ('crawley','gatwick-airport'),('horley','gatwick-airport')]
    return (osl, dpage) in pairs or (dpage, osl) in pairs

# ── AREA LABELS ────────────────────────────────────────────────────────
AREA_LABELS = {
    'richmond': 'Richmond-area',
    'luton': 'Luton-area',
    'gatwick': 'Gatwick-area',
}
AREA_MASTER_SLUGS = {
    'richmond': {'flat': 'richmond-area-taxi', 'dir': 'richmond-area-taxis'},
    'luton': {'flat': 'luton-area-taxi', 'dir': 'luton-area-taxis'},
    'gatwick': {'flat': 'gatwick-area-taxi', 'dir': 'gatwick-area-taxis'},
}

# ── MAIN BUILD ─────────────────────────────────────────────────────────
created = {}
sitemap_add = {}

for site, S in SITES.items():
    created[site] = []
    sitemap_add[site] = []
    for area in S['areas']:
        origins = AREAS[area]
        label = AREA_LABELS[area]
        ms = AREA_MASTER_SLUGS[area]
        master_slug = ms['flat'] if S['flat'] else ms['dir']
        master_url = url_for(S, master_slug)
        origin_groups = []

        for osl, opretty, ola, olo in origins:
            # Build destination list for this origin
            dests = list(TIER_A) + list(TIER_K)  # All origins get airports+ports+stations+venues+Kent+SE London
            # Add boroughs+counties for all Luton/Gatwick origins, key Richmond origins only
            if area != 'richmond' or osl in RICHMOND_KEY:
                dests += TIER_B

            hub_slug = 'taxis-from-%s' % osl
            hub_url = url_for(S, hub_slug)
            routes_fwd = []
            routes_rev = []
            bycat_fwd = {}
            bycat_rev = {}

            for dsl, dpretty, dla, dlo, dpage, cat in dests:
                if should_skip(osl, dpage): continue

                m = max(1, int(round(dist_miles((ola, olo), (dla, dlo)))))
                t = mins_for(m)

                # FORWARD: origin → destination
                slug_f = '%s-to-%s-taxi' % (osl, dpage)
                if not page_exists(S, slug_f):
                    pr = glt_price(m, opretty, dpretty) if S['has_fare'] else None
                    pmin = min(pr.values()) if pr else None
                    routes_fwd.append((slug_f, dpretty, dsl, dpage, m, t, pr, pmin, cat))
                    bycat_fwd.setdefault(cat, []).append((url_for(S, slug_f), '%s to %s' % (opretty, dpretty)))

                # REVERSE: destination → origin
                slug_r = '%s-to-%s-taxi' % (dpage, osl)
                if not page_exists(S, slug_r):
                    pr = glt_price(m, dpretty, opretty) if S['has_fare'] else None
                    pmin = min(pr.values()) if pr else None
                    routes_rev.append((slug_r, dpretty, dsl, dpage, m, t, pr, pmin, cat))
                    bycat_rev.setdefault(cat, []).append((url_for(S, slug_r), '%s to %s' % (dpretty, opretty)))

            # Write forward route pages
            for i, (slug, dpretty, dsl, dpage, m, t, pr, pmin, cat) in enumerate(routes_fwd):
                sibs = [(url_for(S, s2), '%s to %s' % (opretty, d2)) for s2, d2, *_ in
                        [(r[0], r[1]) for r in routes_fwd[max(0,i-2):i] + routes_fwd[i+1:i+3]]][:4]
                hub = {'self': url_for(S, slug), 'origin': hub_url, 'master': master_url}
                h = page_html(site, S, opretty, dpretty, m, t, pmin, pr, osl, dsl, sibs, hub, label, master_url)
                if APPLY:
                    p = path_for(S, slug)
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    open(p, 'w', encoding='utf-8').write(h)
                created[site].append(path_for(S, slug))
                sitemap_add[site].append(S['base'] + url_for(S, slug))

            # Write reverse route pages
            for i, (slug, dpretty, dsl, dpage, m, t, pr, pmin, cat) in enumerate(routes_rev):
                sibs = [(url_for(S, s2), '%s to %s' % (d2, opretty)) for s2, d2, *_ in
                        [(r[0], r[1]) for r in routes_rev[max(0,i-2):i] + routes_rev[i+1:i+3]]][:4]
                hub_r = {'self': url_for(S, slug), 'origin': hub_url, 'master': master_url}
                h = page_html(site, S, dpretty, opretty, m, t, pmin, pr, dsl, osl, sibs, hub_r, label, master_url)
                if APPLY:
                    p = path_for(S, slug)
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    open(p, 'w', encoding='utf-8').write(h)
                created[site].append(path_for(S, slug))
                sitemap_add[site].append(S['base'] + url_for(S, slug))

            # Origin hub page
            all_routes = list(bycat_fwd.items()) + [('Return routes to %s' % opretty, links) for cat, links in bycat_rev.items()]
            if routes_fwd or routes_rev:
                hp = path_for(S, hub_slug)
                if not os.path.exists(hp):
                    intro = 'Fixed-fare taxis from %s: airports, cruise ports, London terminals, event venues, Kent and SE London, all door to door. %s' % (
                        opretty, COPY.get(osl, {}).get('blurb', ''))
                    hh = hubpage(S, 'Taxis from %s' % opretty, intro, sorted(bycat_fwd.items()) + sorted(bycat_rev.items()),
                                 S['base'] + hub_url, master_url, label)
                    if APPLY:
                        os.makedirs(os.path.dirname(hp), exist_ok=True)
                        open(hp, 'w', encoding='utf-8').write(hh)
                    created[site].append(hp)
                    sitemap_add[site].append(S['base'] + hub_url)
                origin_groups.append((url_for(S, hub_slug), 'Taxis from %s' % opretty))

        # Master hub
        mp = path_for(S, master_slug)
        if not os.path.exists(mp):
            if area == 'richmond':
                mintro = 'Door-to-door fixed-fare taxis across the Richmond area to London airports, cruise ports, stations, event venues, Kent, SE London, boroughs and beyond.'
            elif area == 'luton':
                mintro = 'Fixed-fare taxis across the Luton area — Luton, Dunstable, St Albans, Harpenden and every town within ten miles — to airports, cruise ports, stations, Kent, SE London and beyond.'
            else:
                mintro = 'Fixed-fare taxis across the Gatwick area — Crawley, Horley, Redhill, Reigate and every town within ten miles — to airports, cruise ports, stations, Kent, SE London and beyond.'
            mh = hubpage(S, '%s Taxi Routes' % label, mintro, [('Pick-up areas', origin_groups)], S['base'] + master_url, area_label=label)
            if APPLY:
                os.makedirs(os.path.dirname(mp), exist_ok=True)
                open(mp, 'w', encoding='utf-8').write(mh)
            created[site].append(mp)
            sitemap_add[site].append(S['base'] + master_url)

        # Sitemap append
        if APPLY and sitemap_add[site]:
            sm = S['sitemap']
            if os.path.exists(sm):
                s = open(sm, encoding='utf-8').read()
                bak = '/root/px/sitemap-%s.bak-mega1225' % site
                if not os.path.exists(bak):
                    shutil.copy2(sm, bak)
                add = ''.join('<url><loc>%s</loc></url>\n' % u for u in sitemap_add[site] if u not in s)
                if add:
                    s = s.replace('</urlset>', add + '</urlset>')
                    open(sm, 'w', encoding='utf-8').write(s)

    print(site, 'pages:', len(created[site]), 'sample:', created[site][:2])

if APPLY:
    for site in created:
        open('/root/px/mega1225-created-%s.txt' % site, 'w').write('\n'.join(created[site]))
print('MEGA1225 %s total=%d' % ('APPLIED' if APPLY else 'DRY', sum(len(v) for v in created.values())))
