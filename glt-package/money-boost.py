#!/usr/bin/env python3
"""Add trust-badge row + fixed-vs-meter comparison table to all rushxo money pages."""
import re, os

ROOT = '/var/www/rushxo.co.uk'
PAGES = ['index.html', 'airport-transfers.html', 'city-to-city-transfers.html', 'eurostar-transfers.html',
         'cruise-transfers.html', 'heathrow-airport-transfer.html', 'heathrow-airport-transfers.html',
         'gatwick-airport-transfer.html', 'gatwick-airport-transfers.html', 'stansted-airport-transfer.html',
         'stansted-airport-transfers.html', 'luton-airport-transfer.html', 'luton-airport-transfers.html',
         'london-city-airport-transfer.html', 'celebrity-cruises-southampton-cruise-transfers.html',
         'cunard-southampton-cruise-transfers.html', 'disney-cruise-line-southampton-cruise-transfers.html']

chip = ('display:inline-block;background:rgba(212,169,74,.14);border:1px solid #d4a94a;color:inherit;'
        'padding:.35rem .8rem;border-radius:999px;margin:.22rem;font-size:.85rem;white-space:nowrap')
BADGES = ('<div class="rx-trust" style="max-width:1080px;margin:1rem auto;padding:0 1rem;text-align:center">'
          + ''.join(f'<span style="{chip}">{t}</span>' for t in [
              'TfL-licensed operator', 'Fixed fare \u2014 never a surge', 'Flight &amp; train tracking',
              'Free waiting time', 'Meet &amp; greet available', 'Card \u00b7 Apple Pay \u00b7 Invoice', '24/7, 365 days'])
          + '</div>')

row = lambda a, b, c: (f'<tr><td style="padding:.55rem .8rem;border-bottom:1px solid rgba(128,128,128,.25)">{a}</td>'
                       f'<td style="padding:.55rem .8rem;border-bottom:1px solid rgba(128,128,128,.25);text-align:center;font-weight:700;color:#1d7a3c">{b}</td>'
                       f'<td style="padding:.55rem .8rem;border-bottom:1px solid rgba(128,128,128,.25);text-align:center;opacity:.75">{c}</td></tr>')
TABLE = ('<section class="rx-compare" style="max-width:860px;margin:1.6rem auto;padding:0 1rem;overflow-x:auto">'
         '<h2 style="text-align:center">Fixed fare vs the meter</h2>'
         '<table style="width:100%;border-collapse:collapse;font-size:.95rem;background:rgba(255,255,255,.03);border-radius:10px">'
         '<thead><tr><th style="text-align:left;padding:.6rem .8rem"></th>'
         '<th style="padding:.6rem .8rem">Rushxo fixed fare</th><th style="padding:.6rem .8rem">Meter / ride-hail</th></tr></thead><tbody>'
         + row('Price agreed before you travel', '&#10003; Always', '&#10007; Revealed at the end')
         + row('Surge or peak pricing', 'Never', 'Common at busy times')
         + row('Charged per vehicle, not per person', '&#10003;', 'Varies')
         + row('Driver waits if your flight is late', 'Included', 'Usually extra or cancelled')
         + row('Name board &amp; arrivals meet &amp; greet', 'Available', 'Rarely')
         + row('Child seats on request', '&#10003;', 'Hit and miss')
         + '</tbody></table></section>')

done = 0
for p in PAGES:
    f = os.path.join(ROOT, p)
    if not os.path.isfile(f):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'rx-trust' in s:
        continue
    m = re.search(r'<h1.*?</h1>\s*(?:<p.*?</p>)?', s, re.S)
    if not m:
        continue
    s = s[:m.end()] + BADGES + TABLE + s[m.end():]
    open(f, 'w', encoding='utf-8').write(s)
    done += 1
print('money pages boosted:', done)
