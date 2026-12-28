#!/usr/bin/env python3
"""attr1228: road distance and drive time (OpenStreetMap: Nominatim + OSRM) from each London airport to every event venue and
attraction in places1227 -> /root/px/attr1228.json. Resumable, rate limited (1 request per second or slower)."""
import json, os, re, sys, time, math, urllib.request, urllib.parse
PL = {}; exec(open('/root/px/places1227.py', encoding='utf-8').read(), PL); P = PL['P']
AIR = {'Heathrow': (51.4700, -0.4543), 'Gatwick': (51.1537, -0.1821), 'Stansted': (51.8860, 0.2389), 'Luton': (51.8747, -0.3683),
       'London City': (51.5048, 0.0495), 'Southend': (51.5714, 0.6956)}
OUT = '/root/px/attr1228.json'
D = json.load(open(OUT)) if os.path.exists(OUT) else {}
UA = {'User-Agent': 'rxo-routes/1.0 (support.rxo@gmail.com)'}
def getj(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as f: return json.loads(f.read().decode())
ven = {}
for k, v in P.items():
    if v[0] != 'venue': continue
    n = v[3]
    if n in ven or re.search(r'hotels?$', n, re.I): continue
    ven[n] = {'slug': k, 'county': v[1], 'sub': v[2]}
print('venues', len(ven), flush=True)
LON = (51.25, 51.72, -0.56, 0.35)
for n, x in sorted(ven.items()):
    if n in D and D[n].get('ll') is not None: continue
    ok = None
    for q in ('%s, %s, United Kingdom' % (n, 'London' if x['county'] == 'London' else x['county']), '%s, United Kingdom' % n):
        try: res = getj('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'json', 'limit': 3, 'countrycodes': 'gb'}))
        except Exception as ex: print('ERR', n, ex, flush=True); time.sleep(5); res = []
        time.sleep(1.1)
        for r in res:
            la, lo = float(r['lat']), float(r['lon']); dn = r.get('display_name', '').lower()
            if x['county'] == 'London':
                if LON[0] < la < LON[1] and LON[2] < lo < LON[3]: ok = (la, lo); break
            else:
                cw = x['county'].lower().replace('east ', '').replace('west ', '').replace('north ', '').replace('south ', '').split()[0]
                if cw in dn: ok = (la, lo); break
        if ok: break
    D[n] = dict(x, ll=ok, air=D.get(n, {}).get('air', {}))
    json.dump(D, open(OUT, 'w'), ensure_ascii=False)
print('geocoded', sum(1 for v in D.values() if v.get('ll')), 'of', len(D), flush=True)
names = [n for n, v in D.items() if v.get('ll')]
for a, ll in AIR.items():
    todo = [n for n in names if a not in D[n]['air']]
    for i in range(0, len(todo), 90):
        ch = todo[i:i + 90]
        coords = ';'.join('%.5f,%.5f' % (lo, la) for la, lo in [ll] + [D[n]['ll'] for n in ch])
        try: res = getj('https://router.project-osrm.org/table/v1/driving/%s?sources=0&annotations=distance,duration' % coords)
        except Exception as ex: print('OSRM ERR', a, ex, flush=True); time.sleep(10); continue
        if res.get('code') != 'Ok': print('OSRM', res.get('code'), flush=True); time.sleep(5); continue
        for j, n in enumerate(ch):
            dm, du = res['distances'][0][j + 1], res['durations'][0][j + 1]
            if dm is not None: D[n]['air'][a] = [round(dm), round(du)]
        json.dump(D, open(OUT, 'w'), ensure_ascii=False); print('osrm', a, i, len(ch), flush=True); time.sleep(1.5)
print('ATTRDONE', len(names), flush=True)
