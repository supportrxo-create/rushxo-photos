#!/usr/bin/env python3
"""gap1227: route pages for the important missing pairs on each transfer site.
Important = the site's main airport(s) / Southampton cruise  x  every town or London area the site already covers (>=3 routes),
only where the site has NO page for that pair in either direction.
  hlt: Heathrow   gat: Gatwick   lt247, ltt: Luton
  glt, wfc: Heathrow, Gatwick, Stansted, Luton, London City, Southend, Southampton cruise
  totg: same, towns in South East London, Kent, Surrey, East and West Sussex only
  ban: same + Birmingham Airport
Distances: OpenStreetMap (Nominatim geocode, OSRM road route), no Google. Fares: that site's own fare-engine.js (node), standard weekday time.
Modes:
  --count                          read-only counts
  --geo                            geocode towns + OSRM distances -> /root/px/gap1227/geo.json, dist.json (rate limited, cached; resumable)
  --check                          compare fare engine with prices already on existing route pages (read-only)
  --build --site=X [--apply] [--limit=N]
Marker <!--gap1227-->, manifest /root/px/gap1227/<site>/created.txt, sitemap-gap1227.xml
"""
import os, re, sys, json, time, math, html as H, collections, subprocess, urllib.request, urllib.parse, shutil
from urllib.parse import urlparse
ARGS = dict(a[2:].split('=', 1) if '=' in a else (a[2:], '1') for a in sys.argv[1:] if a.startswith('--'))
W = '/root/px/gap1227'; os.makedirs(W, exist_ok=True)
CFG = {'glt': ('/docker/getlondontransfer/html', 'https://getlondontransfer.co.uk', 'cities/winchester/index.html', '/docker/getlondontransfer/html/fare-engine.js'),
       'hlt': ('/docker/heathrowlicensedtaxis/html', 'https://heathrowlicensedtaxis.co.uk', 'taxis-from-fulham/index.html', '/docker/hlt-booking/fare-engine.js'),
       'lt247': ('/docker/lutontaxi247/html', 'https://lutontaxi247.com', 'taxis-from-letchworth/index.html', '/docker/l247-booking/fare-engine.js'),
       'ltt': ('/docker/lutontaxitransfers/html', 'https://lutontaxitransfers.co.uk', 'taxis-from-letchworth/index.html', '/docker/ltt-booking/fare-engine.js'),
       'gat': ('/docker/gatwick-airporttaxis/site', 'https://gatwick-airporttaxis.com', 'taxis-from-crawley/index.html', '/docker/gatwick-airporttaxis/booking-data/fare-engine.js'),
       'totg': ('/var/www/taxionthego.co.uk', 'https://taxionthego.co.uk', 'boroughs/enfield/index.html', '/var/www/taxionthego.co.uk/fare-engine.js'),
       'wfc': ('/var/www/woodfordchauffeurcars.co.uk', 'https://www.woodfordchauffeurcars.co.uk', 'cities/winchester/index.html', '/var/www/woodfordchauffeurcars.co.uk/fare-engine.js'),
       'ban': ('/docker/banburytaxis/site', 'https://banburytaxis.com', None, '/docker/banburytaxis/booking-data/fare-engine.js')}
BRAND = {'glt': 'Get London Transfer', 'hlt': 'Heathrow Licensed Taxis', 'lt247': 'Luton Taxi 247', 'ltt': 'Luton Taxi Transfers', 'gat': 'Gatwick Airport Taxis',
         'totg': 'Taxi On The Go', 'wfc': 'Woodford Chauffeur Cars', 'ban': 'Banbury Taxis'}
ALL7 = ['Heathrow', 'Gatwick', 'Stansted', 'Luton', 'London City', 'Southend', 'Southampton']
MAINS = {'glt': ALL7, 'wfc': ALL7, 'totg': ALL7, 'ban': ALL7 + ['Birmingham'], 'hlt': ['Heathrow'], 'gat': ['Gatwick'], 'lt247': ['Luton'], 'ltt': ['Luton']}
MAINLL = {'Heathrow': (51.4700, -0.4543), 'Gatwick': (51.1537, -0.1821), 'Stansted': (51.8860, 0.2389), 'Luton': (51.8747, -0.3683),
          'London City': (51.5048, 0.0495), 'Southend': (51.5714, 0.6956), 'Southampton': (50.8990, -1.4040), 'Birmingham': (52.4539, -1.7480)}
MAINNAME = {'Heathrow': 'Heathrow Airport', 'Gatwick': 'Gatwick Airport', 'Stansted': 'Stansted Airport', 'Luton': 'Luton Airport', 'London City': 'London City Airport',
            'Southend': 'Southend Airport', 'Southampton': 'Southampton Cruise Port', 'Birmingham': 'Birmingham Airport'}
MAINADDR = {'Heathrow': 'Heathrow Airport (LHR), Hounslow TW6, UK', 'Gatwick': 'Gatwick Airport (LGW), Horley RH6, UK', 'Stansted': 'Stansted Airport (STN), Essex CM24, UK',
            'Luton': 'Luton Airport (LTN), Luton LU2, UK', 'London City': 'London City Airport (LCY), London E16, UK', 'Southend': 'Southend Airport (SEN), Essex SS2, UK',
            'Southampton': 'Southampton Cruise Terminal, Southampton SO14, UK', 'Birmingham': 'Birmingham Airport (BHX), Birmingham B26, UK'}
STN = {"King's Cross": ((51.5308, -0.1238), "King's Cross Station", "King's Cross Station, London N1 9AL, UK"),
       'St Pancras International': ((51.5319, -0.1263), 'St Pancras International', 'St Pancras International Station, London N1C 4QP, UK'),
       'Euston': ((51.5282, -0.1337), 'Euston Station', 'Euston Station, London NW1 2RT, UK'),
       'Paddington': ((51.5154, -0.1755), 'Paddington Station', 'Paddington Station, London W2 1HQ, UK'),
       'Victoria': ((51.4952, -0.1441), 'Victoria Station', 'Victoria Station, London SW1V 1JU, UK'),
       'Waterloo': ((51.5031, -0.1132), 'Waterloo Station', 'Waterloo Station, London SE1 8SW, UK'),
       'Liverpool Street': ((51.5178, -0.0823), 'Liverpool Street Station', 'Liverpool Street Station, London EC2M 7PY, UK'),
       'London Bridge': ((51.5049, -0.0863), 'London Bridge Station', 'London Bridge Station, London SE1 9SP, UK'),
       'Charing Cross': ((51.5080, -0.1247), 'Charing Cross Station', 'Charing Cross Station, London WC2N 5HF, UK'),
       'Cannon Street': ((51.5113, -0.0904), 'Cannon Street Station', 'Cannon Street Station, London EC4N 6AP, UK')}
STN8 = ["King's Cross", 'St Pancras International', 'Euston', 'Paddington', 'Victoria', 'Waterloo', 'Liverpool Street', 'London Bridge']
STNSE = ['London Bridge', 'Victoria', 'Charing Cross', 'Cannon Street', 'Waterloo']
if '--stations' in sys.argv:   # second pass: London termini only (airports done in the first pass)
    MAINS = {'glt': STN8, 'wfc': STN8, 'totg': STNSE, 'hlt': STN8, 'gat': STN8, 'lt247': STN8, 'ltt': STN8, 'ban': STN8}
for g, (ll, nm, ad) in STN.items(): MAINLL[g] = ll; MAINNAME[g] = nm; MAINADDR[g] = ad
TOTG_FOCUS = ('Kent', 'Surrey', 'East Sussex', 'West Sussex')
PL = {}; exec(open('/root/px/places1227.py', encoding='utf-8').read(), PL); info = PL['info']
IDX = json.load(open('/root/px/routeindex.json'))
CANON = {'kingston': 'kingston-upon-thames', 'richmond-upon-thames': 'richmond', 'staines': 'staines-upon-thames', 'sunbury': 'sunbury-on-thames', 'ashford': 'ashford-kent',
         'gillingham': 'gillingham-kent', 'tunbridge-wells': 'royal-tunbridge-wells', 'angel': 'angel-islington', 'camden': 'camden-town',
         'hammersmith-fulham': 'hammersmith-and-fulham', 'kensington-chelsea': 'kensington-and-chelsea', 'barking-dagenham': 'barking-and-dagenham', 'london': 'central-london'}
def sl(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def ekey(s):
    i = info(s)
    return sl(i['name']) if i['type'] in ('airport', 'cruise', 'station', 'venue', 'hotel', 'foreign') else CANON.get(s, s)
def maingroup(i):
    if i['type'] == 'airport' and i['county'] == 'London airports': return i['sub']
    if i['type'] == 'cruise' and 'Southampton' in i['name'] or (i['type'] == 'cruise' and i['county'] == 'Hampshire' and 'Terminal' in i['name'] and 'Portsmouth' not in i['name']): return 'Southampton'
    if i['type'] == 'airport' and i['name'] == 'Birmingham Airport': return 'Birmingham'
    if i['type'] == 'station' and i['county'] == 'London': return i['name']
    return None
RAWMAIN = {'city': 'London City'}   # totg routes/<borough>-to-city/ = London City Airport
def site_data(site):
    rows = IDX[site]; pairs = set(); cnt = collections.Counter(); ex = {}; raw = collections.defaultdict(collections.Counter)
    gpairs = set(); grows = collections.defaultdict(list)
    for r in rows:
        a, b = info(r['os']), info(r['ds'])
        if 'junk' in (a['type'], b['type']): continue
        if (maingroup(a) or maingroup(b) or r['os'] in RAWMAIN or r['ds'] in RAWMAIN):
            try:
                if '<!--gap1227-->' in open(os.path.join(CFG[site][0], r['rel']), encoding='utf-8', errors='replace').read(): continue   # our own page: still a gap
            except OSError: pass
        ka, kb = ekey(r['os']), ekey(r['ds']); pairs.add((ka, kb)); cnt[ka] += 1; cnt[kb] += 1
        ex.setdefault(ka, a); ex.setdefault(kb, b); raw[ka][r['os']] += 1; raw[kb][r['ds']] += 1
        ga, gb = maingroup(a) or RAWMAIN.get(r['os']), maingroup(b) or RAWMAIN.get(r['ds'])
        if ga: gpairs.add((ga, kb)); grows[ga].append((r, 'o'))
        if gb: gpairs.add((gb, ka)); grows[gb].append((r, 'd'))
        for gg, kk in ((ga, kb), (gb, ka)):
            if gg == "King's Cross St Pancras": gpairs.add(("King's Cross", kk)); gpairs.add(('St Pancras International', kk))
    towns = {k for k, i in ex.items() if i['type'] in ('place', 'london') and cnt[k] >= 3 and i['county'] not in (None, 'Other')}
    if site == 'totg': towns = {k for k in towns if ex[k]['county'] in TOTG_FOCUS or (ex[k]['county'] == 'London' and ex[k].get('sub') == 'South East London')}
    gaps = []
    for g in MAINS.get(site, []):
        if g not in grows and g not in STN: continue
        for t in sorted(towns):
            if (g, t) in gpairs: continue
            gaps.append((g, t))
    return dict(rows=rows, cnt=cnt, ex=ex, raw=raw, towns=towns, gaps=gaps, grows=grows)
def town_query(i):
    return '%s, %s, United Kingdom' % (i['name'], 'London' if i['county'] == 'London' else i['county'])
# ---------------- count ----------------
if 'count' in ARGS:
    tot = 0; uniq = set()
    for site in [x for x in CFG if x in MAINS]:
        d = site_data(site); tot += len(d['gaps']); uniq |= {t for g, t in d['gaps']}
        bym = collections.Counter(g for g, t in d['gaps'])
        print('%-6s towns=%4d gaps=%5d  %s' % (site, len(d['towns']), len(d['gaps']), dict(bym)))
    print('total pages', tot, 'unique towns to geocode', len(uniq)); sys.exit()
# ---------------- geo ----------------
UA = {'User-Agent': 'rxo-routes/1.0 (support.rxo@gmail.com)'}
def getj(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as f: return json.loads(f.read().decode())
def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371000 * 2 * math.asin(math.sqrt(h))
GEOF, DISTF = W + '/geo.json', W + '/dist.json'
GEO = json.load(open(GEOF)) if os.path.exists(GEOF) else {}
DIST = json.load(open(DISTF)) if os.path.exists(DISTF) else {}
if 'geo' in ARGS:
    need = {}
    for site in CFG:
        d = site_data(site)
        for g, t in d['gaps']: need[t] = d['ex'][t]
    todo = [t for t in sorted(need) if t not in GEO]
    print('towns', len(need), 'to geocode', len(todo), flush=True)
    LON = (51.25, 51.72, -0.56, 0.35)
    for n, t in enumerate(todo):
        i = need[t]; q = town_query(i)
        try:
            res = getj('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'json', 'limit': 3, 'countrycodes': 'gb', 'addressdetails': 1}))
        except Exception as ex:
            print('ERR', t, ex, flush=True); time.sleep(5); continue
        ok = None
        for x in res:
            la, lo = float(x['lat']), float(x['lon']); dn = x.get('display_name', '').lower()
            if i['county'] == 'London':
                if LON[0] < la < LON[1] and LON[2] < lo < LON[3]: ok = (la, lo); break
            else:
                cw = i['county'].lower().replace('east ', '').replace('west ', '').replace('north ', '').replace('south ', '').split()[0]
                if cw in dn or i['county'].lower() in dn: ok = (la, lo); break
        GEO[t] = {'q': q, 'll': ok, 'name': i['name'], 'county': i['county']}
        if n % 20 == 0:
            json.dump(GEO, open(GEOF, 'w')); print(n, t, ok, flush=True)
        time.sleep(1.1)
    json.dump(GEO, open(GEOF, 'w'))
    # OSRM: one table call per main and batch of 90 towns
    for g, ll in MAINLL.items():
        towns = [t for t, v in GEO.items() if v['ll'] and ('%s|%s' % (g, t)) not in DIST]
        for k in range(0, len(towns), 90):
            chunk = towns[k:k + 90]
            coords = ';'.join('%.5f,%.5f' % (lo, la) for la, lo in [ll] + [GEO[t]['ll'] for t in chunk])
            try:
                res = getj('https://router.project-osrm.org/table/v1/driving/%s?sources=0&annotations=distance,duration' % coords)
            except Exception as ex:
                print('OSRM ERR', g, k, ex, flush=True); time.sleep(10); continue
            if res.get('code') != 'Ok': print('OSRM', res.get('code'), g, k, flush=True); time.sleep(5); continue
            for j, t in enumerate(chunk):
                dm, du = res['distances'][0][j + 1], res['durations'][0][j + 1]
                if dm is None: continue
                st = hav(ll, GEO[t]['ll'])
                DIST['%s|%s' % (g, t)] = [round(dm), round(du), round(st)]
            json.dump(DIST, open(DISTF, 'w')); print('osrm', g, k, len(chunk), flush=True)
            time.sleep(1.5)
    print('geo done: towns with coords', sum(1 for v in GEO.values() if v['ll']), 'of', len(GEO), 'distances', len(DIST), flush=True); sys.exit()
if 'pc' in ARGS:   # postcode for each geocoded town (reverse geocode), so the fare engine sees the same zone as the booking form
    todo = [t for t, v in GEO.items() if v['ll'] and 'pc' not in v]
    print('postcodes to look up', len(todo), flush=True)
    for n, t in enumerate(todo):
        la, lo = GEO[t]['ll']
        try:
            res = getj('https://nominatim.openstreetmap.org/reverse?' + urllib.parse.urlencode({'lat': la, 'lon': lo, 'format': 'json', 'zoom': 17, 'addressdetails': 1}))
            pc = (res.get('address') or {}).get('postcode') or ''
        except Exception as ex:
            print('ERR', t, ex, flush=True); time.sleep(5); continue
        GEO[t]['pc'] = pc.upper().strip()
        if n % 25 == 0: json.dump(GEO, open(GEOF, 'w')); print(n, t, pc, flush=True)
        time.sleep(1.1)
    json.dump(GEO, open(GEOF, 'w')); print('pc done', sum(1 for v in GEO.values() if v.get('pc')), flush=True); sys.exit()
# ---------------- fares ----------------
VEH = [('Saloon', 'Saloon', '1-4 passengers'), ('MPV', 'MPV', ''), ('Executive', 'Executive', ''), ('9 Seater', '9 Seater', ''), ('V Class', 'V Class', '')]
NODE = r'''
const F = require(process.argv[2]); const jobs = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const when = new Date(2027, 0, 13, 12, 0, 0); const V = ["Saloon", "MPV", "Executive", "9 Seater", "V Class"]; const out = [];
for (const j of jobs) { const r = {}; for (const v of V) { try { r[v] = F.price(v, j.mi, j.pu, j.dr, false, when).total; } catch (e) { r[v] = null; } } out.push(r); }
process.stdout.write(JSON.stringify(out));
'''
open(W + '/fare.js', 'w').write(NODE)
def fares(site, jobs):
    if not jobs: return []
    p = subprocess.run(['node', W + '/fare.js', CFG[site][3]], input=json.dumps(jobs), capture_output=True, text=True, timeout=600)
    if p.returncode: raise SystemExit('node error ' + p.stderr[:500])
    return json.loads(p.stdout)
def addr(i):
    g = maingroup(i)
    if g: return MAINADDR[g]
    for t, v in GEO.items():
        if v.get('name') == i['name'] and v.get('county') == i['county'] and v.get('pc'):
            return '%s, %s %s, UK' % (i['name'], 'London' if i['county'] == 'London' else i['county'], v['pc'])
    return town_query(i).replace('United Kingdom', 'UK')
if 'check' in ARGS:
    for site in CFG:
        ROOT = CFG[site][0]; d = site_data(site); samp = []
        for r in d['rows'][::max(1, len(d['rows']) // 400)]:
            a, b = info(r['os']), info(r['ds'])
            if not (maingroup(a) or maingroup(b)): continue
            p = os.path.join(ROOT, r['rel']); t = re.sub(r'<[^>]+>', ' ', open(p, encoding='utf-8', errors='replace').read()); t = H.unescape(t)
            mm = re.search(r'(\d{1,3}(?:\.\d)?)\s*(?:mi\b|miles)', t); pm = re.search(r'Saloon[^£]{0,80}£\s?(\d{2,4})', t)
            if mm and pm: samp.append((r, float(mm.group(1)), int(pm.group(1))))
            if len(samp) >= 8: break
        fs = fares(site, [{'mi': mi, 'pu': addr(info(r['os'])), 'dr': addr(info(r['ds']))} for r, mi, p in samp])
        print(site, ' '.join('%s:%gmi page£%d eng£%s' % (r['rel'][:28], mi, p, f['Saloon']) for (r, mi, p), f in zip(samp, fs)))
    sys.exit()
# ---------------- build ----------------
SITE = ARGS['site']; APPLY = 'apply' in ARGS; LIMIT = int(ARGS.get('limit', '0') or 0)
ROOT, DOM, TPL, FE = CFG[SITE]
MARK = '<!--gap1227-->'; PASS = 'stn' if 'stations' in ARGS else ''; BAK = W + '/' + SITE + ('-stn' if PASS else ''); os.makedirs(BAK, exist_ok=True)
o10 = open('/root/px/orig10.py', encoding='utf-8').read(); sa = sys.argv; sys.argv = ['orig10', '--site=' + ('glt' if SITE in ('totg', 'wfc', 'ban') else SITE)]
NS = {}; exec(o10[:o10.index('def main')], NS); sys.argv = sa
PROF, slugify, clean, BADRX = NS['PROF'], NS['slugify'], NS['clean'], NS['BADRX']
D = site_data(SITE); e = H.escape
def load_shell():
    if TPL and os.path.exists(os.path.join(ROOT, TPL)): return open(os.path.join(ROOT, TPL), encoding='utf-8', errors='replace').read()
    for r in D['rows']:
        p = os.path.join(ROOT, r['rel'])
        if os.path.isfile(p): return open(p, encoding='utf-8', errors='replace').read()
SHELL = load_shell()
# booking link: most common same-site href containing "book"
bk = collections.Counter(h for h in re.findall(r'href="([^"#?]*book[^"]*)"', SHELL, re.I) if not h.startswith('http') or urlparse(h).netloc in urlparse(DOM).netloc)
BOOK = bk.most_common(1)[0][0] if bk else '/'
PADTOP = {'hlt': 120}.get(SITE, 18)
CSS = ('<style id="gp1227">.gp1227{max-width:1060px;margin:0 auto;padding:%dpx 20px 30px}.gp1227 .crumb{font-size:.9rem;opacity:.8;margin:0 0 10px}' % PADTOP +
       '.gp1227 .crumb a{text-decoration:none}.gp1227 h1{margin:8px 0 10px}.gp1227 .lead{font-size:1.06rem;line-height:1.6;max-width:860px}.gp1227 h2{margin:28px 0 10px}'
       '.gp1227 h3{margin:16px 0 6px;font-size:1.04rem}.gp1227 table.fares{border-collapse:collapse;min-width:280px;max-width:520px;width:100%;margin:6px 0}'
       '.gp1227 table.fares th,.gp1227 table.fares td{padding:8px 10px;border-bottom:1px solid rgba(127,127,127,.3);text-align:left}.gp1227 table.fares td.r{text-align:right;font-weight:700}'
       '.gp1227 .facts{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}.gp1227 .facts div{border:1px solid rgba(127,127,127,.3);border-radius:10px;padding:10px 14px;min-width:150px}'
       '.gp1227 .facts b{display:block;font-size:1.25rem}.gp1227 .cta{display:inline-block;margin:12px 0;padding:12px 20px;border-radius:8px;background:#111;color:#fff;text-decoration:none;font-weight:700}'
       '.gp1227 ul.grid{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:4px 18px}'
       '.gp1227 ul.grid li a{display:block;padding:5px 0;text-decoration:none;border-bottom:1px dashed rgba(127,127,127,.3)}.gp1227 .note{font-size:.92rem;opacity:.85;max-width:760px}'
       '.gp1227 .prof ul{padding-left:20px}.gp1227 .src{font-size:.8rem;opacity:.7;margin-top:24px}</style>')
def tmpl_for(g):
    """URL template and direction for main group g on this site, from its existing pages
    (a station the site has no page for yet: the site's most common route URL shape, town first)."""
    c = collections.Counter(); canon = {}
    if g in STN and not D['grows'].get(g):
        for r in D['rows']:
            key = '%s-to-%s' % (r['os'], r['ds'])
            if key in r['rel']: c[r['rel'].replace(key, '{T}-to-{M}', 1)] += 1; canon.setdefault(r['rel'].replace(key, '{T}-to-{M}', 1), r)
        t = c.most_common(1)[0][0]; mslug = sl(MAINNAME[g])
        src = open(os.path.join(ROOT, canon[t]['rel']), encoding='utf-8', errors='replace').read(40000)
        mc = re.search(r'rel="canonical"\s+href="([^"]+)"', src)
        style = 'html' if (mc and mc.group(1).endswith('.html')) else ('slash' if (mc is None or mc.group(1).endswith('/')) else 'bare')
        if SITE == 'totg' and not t.endswith('/index.html'): style = 'bare'
        return t, mslug, style
    for r, side in D['grows'][g]:
        rel = r['rel']; o, d_ = r['os'], r['ds']; key = '%s-to-%s' % (o, d_)
        if key not in rel: continue
        mslug = o if side == 'o' else d_
        t = rel.replace(key, ('{M}-to-{T}' if side == 'o' else '{T}-to-{M}'), 1)
        c[(t, mslug)] += 1; canon.setdefault(t, r)
    (t, mslug), n = c.most_common(1)[0]
    p = os.path.join(ROOT, canon[t]['rel']); src = open(p, encoding='utf-8', errors='replace').read(40000)
    mc = re.search(r'rel="canonical"\s+href="([^"]+)"', src)
    style = 'html' if (mc and mc.group(1).endswith('.html')) else ('slash' if (mc is None or mc.group(1).endswith('/')) else 'bare')
    if SITE == 'totg' and not t.endswith('/index.html'): style = 'bare'   # totg serves /x.html at /x and 301s /x/
    return t, mslug, style
def url_of(rel, style):
    if rel.endswith('/index.html'): return DOM + '/' + rel[:-10]
    if style == 'html': return DOM + '/' + rel
    return DOM + '/' + rel[:-5] + ('/' if style == 'slash' else '')
def exists_url(rel): return os.path.exists(os.path.join(ROOT, rel))
def town_hub(k):
    for cand in ('cities/%s/index.html', 'taxis-from-%s/index.html', 'taxis-from-%s.html', '%s-area-taxis/index.html', 'boroughs/%s/index.html'):
        rel = cand % k
        if exists_url(rel): return '/' + (rel[:-10] if rel.endswith('index.html') else rel)
    return None
def prof_html(name, p, keys):
    if not p: return '', []
    ul = lambda xs: '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in xs if isinstance(x, str))
    T = {'overview': 'About %s', 'transport': 'Getting around %s', 'airport_notes': 'Airport transfers from %s', 'pickups': 'Pickup points in %s', 'landmarks': 'Popular places in %s',
         'hotels': 'Hotels in %s', 'local_tips': 'Local tips for %s', 'timing': 'When to travel from %s', 'parking': 'Parking and waiting in %s', 'luggage': 'Luggage and vehicles for %s'}
    s = []
    for x in keys:
        v = p.get(x)
        if not v: continue
        if isinstance(v, list): s.append('<h3>%s</h3>%s' % (T[x] % e(name), ul(v)))
        else: s.append('<h3>%s</h3><p>%s</p>' % (T[x] % e(name), e(v)))
    blk = ''.join(s)
    if BADRX.search(blk): return '', []
    faqs = [qa for qa in p.get('faqs', []) if isinstance(qa, list) and len(qa) == 2 and not BADRX.search(qa[0] + ' ' + qa[1])]
    return blk, faqs
def related(k, excl, limit=10):
    out = []
    for r in D['rows']:
        if ekey(r['os']) == k or ekey(r['ds']) == k:
            if r['rel'] in excl: continue
            a, b = info(r['os']), info(r['ds'])
            if 'junk' in (a['type'], b['type']): continue
            out.append(('/' + (r['rel'][:-10] if r['rel'].endswith('index.html') else r['rel']), '%s to %s' % (a['name'], b['name'])))
    seen = set(); res = []
    for u, t in out:
        if t in seen: continue
        seen.add(t); res.append((u, t))
    return res[:limit]
def main_related(g, county, limit=10):
    res = []; seen = set()
    for r, side in D['grows'][g]:
        oth = info(r['ds'] if side == 'o' else r['os'])
        if oth['county'] != county: continue
        t = '%s to %s' % (info(r['os'])['name'], info(r['ds'])['name'])
        if t in seen: continue
        seen.add(t); res.append(('/' + (r['rel'][:-10] if r['rel'].endswith('index.html') else r['rel']), t))
    return res[:limit]
def HUBURL(g, hk):
    if g == 'Southampton': return '/hubs/southampton-cruise/'
    if g in STN: return '/hubs/london-stations/%s/' % sl(g)
    return '/hubs/london-airports/%s/' % hk
def build_page(rel, url, g, t, mi, fare, outbound):
    ti = D['ex'][t]; tn = ti['name']; mn = MAINNAME[g]
    on, dn = (mn, tn) if outbound else (tn, mn)
    is_stn = g in STN; is_air = g != 'Southampton' and not is_stn
    cty = 'London' if ti['county'] == 'London' else ti['county']
    mi_s = ('%d' % round(mi)) if mi >= 10 else ('%.1f' % mi).rstrip('0').rstrip('.')
    sal = fare['Saloon']
    title = '%s to %s Taxi | From £%d | %s' % (on, dn, sal, BRAND[SITE])
    if len(title) > 70: title = '%s to %s Taxi | From £%d' % (on, dn, sal)
    extra = ' Flight tracking and meet and greet included.' if is_air else (' Meet and greet at the station.' if is_stn else ' Cars sized for cruise luggage.')
    desc = 'Pre-booked %s to %s taxi, about %s miles by road. Saloon from £%d, MPV from £%s. Fixed fare agreed when you book.%s' % (on, dn, mi_s, sal, fare['MPV'], extra)
    lead = ('Pre-booked private hire from %s to %s, about %s miles by road. Your fixed fare is agreed when you book, so the price does not change with traffic. ' % (e(on), e(dn), mi_s))
    if is_air: lead += 'We track your flight and the driver meets you in arrivals, so a delayed landing is covered. '
    elif is_stn: lead += 'Tell us your train time when you book; with meet and greet the driver meets you at %s. ' % e(mn)
    else: lead += 'Pick a car with room for cruise cases; estates, MPVs and larger vehicles carry the most luggage. '
    lead += 'Cars are available for groups and extra luggage.'
    rows = ''.join('<tr><td>%s</td><td class="r">from £%d</td></tr>' % (e(lab), fare[v]) for v, lab, _ in VEH if fare.get(v))
    body = '<h1>%s to %s Taxi</h1><p class="lead">%s</p>' % (e(on), e(dn), lead)
    body += ('<div class="facts"><div><span>Distance by road</span><b>about %s miles</b></div><div><span>Saloon fare</span><b>from £%d</b></div>'
             '<div><span>Booking</span><b>fixed fare</b></div></div>') % (mi_s, sal)
    body += '<a class="cta" href="%s">Get your exact fare and book</a>' % e(BOOK)
    body += '<h2>%s to %s fares</h2><table class="fares"><thead><tr><th>Vehicle</th><th>One way</th></tr></thead><tbody>%s</tbody></table>' % (e(on), e(dn), rows)
    body += ('<p class="note">Guide fares for a one-way journey at a standard weekday time, worked out from the road distance with our fare calculator. '
             'Enter both addresses in the booking form to see your exact fixed fare before you pay; night, bank holiday and return journeys are priced there.</p>')
    # profiles
    tp = clean(PROF.get(slugify(t) or '', {}) or {})
    ph, tfaq = prof_html(tn, tp, ['overview', 'pickups', 'landmarks', 'local_tips', 'airport_notes' if is_air else 'luggage'])
    if ph: body += '<h2>%s: local guide</h2><div class="prof">%s</div>' % (e(tn), ph)
    mp = clean(PROF.get(slugify(mn) or '', {}) or {})
    mh, mfaq = prof_html(mn, mp, ['pickups', 'local_tips'])
    if mh: body += '<h2>At %s</h2><div class="prof">%s</div>' % (e(mn), mh)
    faqs = [('How far is it from %s to %s?' % (on, dn), 'About %s miles by road. Journey time depends on traffic and the time of day.' % mi_s),
            ('How much is a taxi from %s to %s?' % (on, dn), 'A saloon starts from £%d and an MPV from £%s one way at a standard weekday time. Your exact fixed fare is shown when you enter both addresses.' % (sal, fare['MPV'])),
            ('Is the fare fixed?', 'Yes. The fare is agreed when you book and does not change with traffic or the route the driver takes.'),
            ('Can I book a bigger car for a group or extra luggage?', 'Yes. MPV, Executive, 9 Seater and V Class cars are available; choose the vehicle in the booking form.')]
    if is_air: faqs.append(('What happens if my flight is delayed?', 'We track your flight and adjust the pickup to your actual landing time.'))
    if is_stn: faqs.append(('Where does the driver meet me at %s?' % mn, 'With meet and greet the driver meets you at the station; the meeting point is confirmed with your booking.'))
    faqs += [tuple(x) for x in tfaq[:3]]
    body += '<h2>Questions about %s to %s</h2>%s' % (e(on), e(dn), ''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in faqs))
    # links
    rel_t = related(t, {rel}); rel_m = main_related(g, ti['county'])
    if rel_m: body += '<h2>More %s routes in %s</h2><ul class="grid">%s</ul>' % (e(mn), e(cty), ''.join('<li><a href="%s">%s</a></li>' % (e(u), e(x)) for u, x in rel_m))
    if rel_t: body += '<h2>More routes from %s</h2><ul class="grid">%s</ul>' % (e(tn), ''.join('<li><a href="%s">%s</a></li>' % (e(u), e(x)) for u, x in rel_t))
    hub = []
    hk = sl(mn)
    for u, lab in ((HUBURL(g, hk), 'All %s routes' % mn),
                   (town_hub(t), 'All %s routes' % tn), ('/counties/%s/' % sl(cty), 'Taxis in %s' % cty), ('/hubs/', 'All route hubs')):
        if u and exists_url(u.strip('/') + '/index.html' if u.endswith('/') else u.lstrip('/')): hub.append('<a href="%s">%s</a>' % (e(u), e(lab)))
    if hub: body += '<p>%s</p>' % ' &middot; '.join(hub)
    body += '<p class="src">Road distance estimated from OpenStreetMap data, &copy; OpenStreetMap contributors.</p>'
    crumbs = [('Home', '/'), ('Route hubs', '/hubs/'), (mn, HUBURL(g, hk)), ('%s to %s' % (on, dn), urlparse(url).path)]
    # assemble
    tt = SHELL
    tt = re.sub(r'<title>.*?</title>', '<title>%s</title>' % e(title), tt, count=1, flags=re.S)
    for rx in (r'<meta[^>]+name="description"[^>]*>', r'<link[^>]+rel="canonical"[^>]*>', r'<link[^>]+hreflang=[^>]*>', r'<meta[^>]+name="robots"[^>]*>',
               r'<meta[^>]+property="og:(?:title|description|url)"[^>]*>', r'<meta[^>]+name="twitter:(?:title|description)"[^>]*>'):
        tt = re.sub(rx, '', tt, flags=re.I)
    tt = re.sub(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', '', tt, flags=re.S | re.I)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (n, u) in enumerate(crumbs)]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
          {"@context": "https://schema.org", "@type": "TaxiService", "name": '%s to %s Taxi' % (on, dn), "provider": {"@type": "Organization", "name": BRAND[SITE], "url": DOM + '/'},
           "areaServed": [on, dn], "offers": {"@type": "Offer", "priceCurrency": "GBP", "price": sal, "description": "Saloon, one way, guide fare"}}]
    head = ('<meta name="description" content="%s"><link rel="canonical" href="%s"><meta name="robots" content="index,follow"><meta property="og:title" content="%s">'
            '<meta property="og:description" content="%s"><meta property="og:url" content="%s">%s%s') % (
        e(desc), url, e(title), e(desc), url, ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld), CSS)
    tt = tt.replace('</head>', head + '</head>', 1)
    cr = ' &rsaquo; '.join('<a href="%s">%s</a>' % (u, e(n)) for n, u in crumbs[:-1]) + ' &rsaquo; ' + e(crumbs[-1][0])
    inner = MARK + '<div class="gp1227"><nav class="crumb" aria-label="Breadcrumb">%s</nav>%s</div>' % (cr, body)
    if re.search(r'(?:\+44|\b0\d{3,4})[\s\d]{6,}', re.sub(r'<script.*?</script>', '', inner, flags=re.S)): return None
    m = re.search(r'<main[^>]*>', tt)
    if m:
        end = tt.find('</main>', m.end())
        if end < 0: end = tt.find('<footer', m.end())
        tt = tt[:m.end()] + inner + tt[end:]
    else:
        f = tt.find('<footer'); tt = tt[:f] + '<main>' + inner + '</main>' + tt[f:]
    return tt
# plan
plan = []; skip = collections.Counter(); T = {}
for g, t in D['gaps']:
    if g not in T: T[g] = tmpl_for(g)
    tpl, mslug, style = T[g]
    v = DIST.get('%s|%s' % (g, t))
    if not v: skip['nodist'] += 1; continue
    dm, du, st = v
    if dm < 1500 or dm > 700000 or dm < st * 0.95 or dm > st * 2.6: skip['baddist'] += 1; continue
    if g in STN and not (4828 <= dm <= 96561): skip['stn-range'] += 1; continue   # stations: 3-60 miles only
    tslug = D['raw'][t].most_common(1)[0][0]
    rel = tpl.replace('{M}', mslug).replace('{T}', tslug)
    ours = exists_url(rel) and MARK in open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace').read()
    if not ours and (exists_url(rel) or exists_url(rel.replace('/index.html', '.html')) or exists_url(rel.replace('.html', '/index.html'))): skip['exists'] += 1; continue
    plan.append((g, t, rel, url_of(rel, style), dm / 1609.344, tpl.startswith('{M}')))
if LIMIT: plan = plan[:LIMIT]
print(SITE, 'gaps', len(D['gaps']), 'plan', len(plan), 'skips', dict(skip), 'book', BOOK, 'templates', {g: v[0] for g, v in T.items()})
F = fares(SITE, [{'mi': round(mi, 1), 'pu': (MAINADDR[g] if ob else addr(D['ex'][t])), 'dr': (addr(D['ex'][t]) if ob else MAINADDR[g])} for g, t, rel, url, mi, ob in plan])
made = 0; urls = []; bad = 0
for (g, t, rel, url, mi, ob), fare in zip(plan, F):
    if not fare.get('Saloon') or fare['Saloon'] < 30: bad += 1; continue
    html = build_page(rel, url, g, t, mi, fare, ob)
    if not html: bad += 1; continue
    made += 1; urls.append(url)
    if made <= 3: print('  sample', url, '%.1fmi' % mi, fare)
    if APPLY:
        p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(html)
if APPLY:
    cf = os.path.join(BAK, 'created.txt'); prev = open(cf).read().split() if os.path.exists(cf) else []
    allu = sorted(set(urls) if not LIMIT else set(prev) | set(urls)); stale = set(prev) - set(allu) if len(allu) >= 0.5 * len(prev) else set(); open(cf, 'w').write('\n'.join(allu))
    sm = os.path.join(ROOT, 'sitemap-gap1227%s.xml' % PASS)
    open(sm, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join('<url><loc>%s</loc></url>' % e(u) for u in allu))
    smi = os.path.join(ROOT, 'sitemap.xml')
    if os.path.exists(smi):
        s = open(smi, encoding='utf-8').read()
        if not os.path.exists(os.path.join(BAK, 'sitemap.xml.bak')): shutil.copy2(smi, os.path.join(BAK, 'sitemap.xml.bak'))
        if '<sitemapindex' in s and ('sitemap-gap1227%s.xml' % PASS) not in s:
            s = s.replace('</sitemapindex>', '<sitemap><loc>%s/sitemap-gap1227%s.xml</loc></sitemap>\n</sitemapindex>' % (DOM, PASS))
        elif '<urlset' in s:
            for u in stale: s = s.replace('<url><loc>%s</loc></url>\n' % e(u), '')
            have = set(re.findall(r'<loc>([^<]+)</loc>', s))
            s = s.replace('</urlset>', ''.join('<url><loc>%s</loc></url>\n' % e(u) for u in allu if u not in have) + '</urlset>')
        open(smi, 'w', encoding='utf-8').write(s)
print('gap1227 %s: written=%d bad=%d %s' % (SITE, made, bad, 'APPLIED' if APPLY else 'DRY'))
