#!/usr/bin/env python3
"""gapcount1227 (read-only): per site, missing route pages between main places (London airports, Southampton cruise,
London termini, top event venues) and the towns/London areas the site already covers (>=3 routes)."""
import json, re, collections, sys
PL = {}; exec(open('/root/px/places1227.py').read(), PL); info = PL['info']
IDX = json.load(open('/root/px/routeindex.json'))
CANON = {'kingston': 'kingston-upon-thames', 'richmond-upon-thames': 'richmond', 'staines': 'staines-upon-thames', 'sunbury': 'sunbury-on-thames', 'ashford': 'ashford-kent',
         'gillingham': 'gillingham-kent', 'tunbridge-wells': 'royal-tunbridge-wells', 'angel': 'angel-islington', 'camden': 'camden-town',
         'hammersmith-fulham': 'hammersmith-and-fulham', 'kensington-chelsea': 'kensington-and-chelsea', 'barking-dagenham': 'barking-and-dagenham', 'london': 'central-london'}
def sl(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def ekey(s):
    i = info(s)
    return sl(i['name']) if i['type'] in ('airport', 'cruise', 'station', 'venue', 'hotel', 'foreign') else CANON.get(s, s)
VENUE_TOP = int(sys.argv[1]) if len(sys.argv) > 1 else 10
tot = 0
for site, rows in IDX.items():
    pairs = set(); cnt = collections.Counter(); ex = {}
    for r in rows:
        a, b = info(r['os']), info(r['ds'])
        if 'junk' in (a['type'], b['type']): continue
        ka, kb = ekey(r['os']), ekey(r['ds']); pairs.add((ka, kb)); cnt[ka] += 1; cnt[kb] += 1
        ex.setdefault(ka, a); ex.setdefault(kb, b)
    main = {k for k, i in ex.items() if (i['type'] == 'airport' and i['county'] == 'London airports') or k == 'southampton-cruise-port'
            or (i['type'] == 'station' and i['county'] == 'London')}
    ven = sorted([k for k, i in ex.items() if i['type'] == 'venue'], key=lambda k: -cnt[k])[:VENUE_TOP]
    main |= set(ven)
    towns = {k for k, i in ex.items() if i['type'] in ('place', 'london') and cnt[k] >= 3}
    miss_dir = sum(1 for m in main for t in towns if (t, m) not in pairs) + sum(1 for m in main for t in towns if (m, t) not in pairs)
    miss_any = sum(1 for m in main for t in towns if (t, m) not in pairs and (m, t) not in pairs)
    miss_to = sum(1 for m in main for t in towns if (t, m) not in pairs)
    tot += miss_to
    print('%-6s main=%3d towns=%4d  missing town->main=%6d  missing both dirs=%6d  pairs with no page either way=%6d' % (site, len(main), len(towns), miss_to, miss_dir, miss_any))
print('total town->main missing', tot)
