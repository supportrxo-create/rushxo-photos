#!/usr/bin/env python3
import re, json, glob, os, shutil
D = '/docker/getlondontransfer/html'
B = '/root/xlink-backup/'

# 1) truncated JSON-LD block on cruise-port-transfers.html
f = D + '/cruise-port-transfers.html'
s = open(f, encoding='utf-8').read()
shutil.copy(f, B + 'glt-cruise-port-transfers.html')
t = re.sub(r'<script type="application/ld\+json">\s*\{\s*"@context":\s*"https://schema\.org",\s*"@type":\s*(?=<script type="application/ld\+json">)', '', s, count=1)
open(f, 'w', encoding='utf-8').write(t)
bad = 0
for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
    try: json.loads(b)
    except Exception: bad += 1
print('cruise-port-transfers: removed truncated block' if t != s else 'cruise-port-transfers: pattern not found', '| invalid blocks now:', bad)

# 2) thin route pages: add real route facts from the enrichment dataset
data = {}
for j in glob.glob('/docker/getlondontransfer/enrichment-data/*.json'):
    try:
        for e in json.load(open(j)):
            data[e.get('slug', '')] = e
    except Exception: pass
n = 0
for f in glob.glob(D + '/*-to-*-taxi.html'):
    if os.path.getsize(f) >= 8192: continue
    slug = os.path.basename(f)[:-5]
    e = data.get(slug)
    if not e: continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'glt-route-facts' in s: continue
    o, d = e.get('origin', ''), e.get('destination', '')
    mi, mins, note = e.get('distance_miles'), e.get('typical_minutes'), e.get('route_note', '')
    items = []
    if mi: items.append(f'<li><strong>Distance:</strong> about {round(float(mi))} miles</li>')
    if mins:
        m = int(mins); lo, hi = 5 * round(m * .95 / 5), 5 * round(m * 1.3 / 5)
        items.append(f'<li><strong>Typical journey:</strong> {lo}&ndash;{hi} minutes, depending on traffic</li>')
    items.append('<li><strong>Price:</strong> fixed fare for the whole car, confirmed before you travel</li>')
    sec = (f'<section class="glt-route-facts" style="max-width:860px;margin:24px auto;padding:0 20px">'
           f'<h2>{o} to {d}: route facts</h2><ul>{"".join(items)}</ul>'
           + (f'<p>{note}</p>' if note else '') +
           '<p><a href="/booking.html" style="display:inline-block;background:#e6b84f;color:#0a1a33;font-weight:700;'
           'padding:12px 22px;border-radius:8px;text-decoration:none">Get a fixed fare</a></p></section>')
    shutil.copy(f, B + 'glt-thin-' + os.path.basename(f))
    pos = s.find('</main>')
    if pos < 0: pos = s.find('<footer')
    if pos < 0: continue
    s = s[:pos] + sec + s[pos:]
    open(f, 'w', encoding='utf-8').write(s); n += 1
print('route facts added to', n, 'thin pages')
