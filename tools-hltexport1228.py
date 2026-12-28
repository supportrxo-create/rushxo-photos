#!/usr/bin/env python3
"""hltexport1228: public CSV downloads on HLT (also the data source for the printable PDFs)
  /tools/data/heathrow-taxi-fares.csv              place, county, miles, from-fares by vehicle (the same fares as the route pages)
  /tools/data/nearest-airport-to-london-venues.csv  venue, area, road miles and drive minutes from each London airport (OpenStreetMap)"""
import os, csv, json, io
G = {'LIBONLY': True, '__name__': 'lib'}
try: exec(compile(open('/root/px/hlttools1228.py', encoding='utf-8').read(), 'hlttools1228', 'exec'), G)
except SystemExit: pass
ROOT, DEST, LABEL = G['ROOT'], G['DEST'], G['LABEL']
ORDER = ['saloon', 'mpv', 'exec', 'vclass', 'mini']
out = os.path.join(ROOT, 'tools', 'data'); os.makedirs(out, exist_ok=True)
b = io.StringIO(); w = csv.writer(b)
w.writerow(['Heathrow to/from', 'County or area', 'Road miles'] + ['%s from GBP' % LABEL[k] for k in ORDER] + ['Route page'])
for d in DEST: w.writerow([d['n'], d['c'], d['mi']] + [d['p'].get(k, '') for k in ORDER] + ['https://heathrowlicensedtaxis.co.uk' + d['u']])
open(os.path.join(out, 'heathrow-taxi-fares.csv'), 'w', encoding='utf-8').write(b.getvalue())
A = json.load(open('/root/px/attr1228.json', encoding='utf-8'))
AIRS = ['Heathrow', 'Gatwick', 'Stansted', 'Luton', 'London City', 'Southend']
b = io.StringIO(); w = csv.writer(b)
w.writerow(['Venue or attraction', 'Area', 'Closest airport'] + ['%s miles' % a for a in AIRS] + ['%s minutes without traffic' % a for a in AIRS])
for n, v in sorted(A.items()):
    if not v.get('ll') or len(v.get('air', {})) < 6: continue
    mi = {a: round(v['air'][a][0] / 1609.344, 1) for a in AIRS}; mn = {a: round(v['air'][a][1] / 60) for a in AIRS}
    area = ('London' + (', ' + v['sub'] if v.get('sub') else '')) if v['county'] == 'London' else v['county']
    w.writerow([n, area, min(AIRS, key=lambda a: mi[a])] + [mi[a] for a in AIRS] + [mn[a] for a in AIRS])
open(os.path.join(out, 'nearest-airport-to-london-venues.csv'), 'w', encoding='utf-8').write(b.getvalue())
print('exported', len(DEST), 'fares; venues csv written to', out)
