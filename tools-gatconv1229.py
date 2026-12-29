#!/usr/bin/env python3
"""Conversion fixes on gatwick-airporttaxis.com route pages, from the buyer
review: (1) on routes where neither end is an airport/cruise port, swap the
airport-only hero claims for door-to-door equivalents that the site already
publishes; (2) add a 3-step 'How booking works' strip (published claims only)
with a luggage-reassurance line; (3) add a mobile-only sticky CTA bar using the
site's own booking link and published phone number. Idempotent via markers.
Undo log: /root/px/gatconv1229.jsonl (path + which changes)."""
import os, re, json, sys

ROOT = '/docker/gatwick-airporttaxis/site'
UNDO = '/root/px/gatconv1229.jsonl'
APPLY = '--apply' in sys.argv

AIRPORTY = ('gatwick', 'heathrow', 'luton', 'stansted', 'airport', 'southend',
            'cruise', 'dover', 'southampton', 'terminal', 'port', 'tilbury',
            'harwich', 'portsmouth')

HERO_SWAPS = [
    ('<span>Driver meets you in arrivals</span>',
     '<span>Driver meets you at the door</span>'),
    ('<span>We track flights &amp; ships</span>',
     '<span>Pre-booked, licensed private hire</span>'),
    ('<span>Free 60-minute airport wait</span>',
     '<span>Free 30-minute pickup wait</span>'),
]

STEPS = ('<section class="gat-steps-1229" style="margin:2rem 0;background:#18202b;'
         'border-radius:14px;padding:1.2rem 1.4rem">'
         '<h2 style="margin-top:0">How booking works</h2>'
         '<ol style="line-height:1.9;padding-left:1.3rem;margin:.6rem 0">'
         '<li><b>Get your fixed price</b> &mdash; tell us your pickup, destination and time; '
         'the quote is one price for the whole car.</li>'
         '<li><b>Confirm your booking</b> &mdash; the fare is locked from that moment: '
         'no meter, no surge, nothing added on the day.</li>'
         '<li><b>Travel</b> &mdash; your driver arrives pre-booked, and you can cancel or '
         'change free of charge up to 24 hours before pickup.</li></ol>'
         '<p style="margin:.4rem 0 0;color:#dbe4ef;font-size:.95rem">Travelling with a group '
         'or extra luggage? Say so when you book and we&#39;ll confirm the right car.</p>'
         '</section>')

BAR = ('<div class="gat-cta-1229" style="position:fixed;bottom:0;left:0;right:0;z-index:70;'
       'display:flex;gap:8px;padding:10px 12px;background:rgba(16,20,24,.96);'
       'border-top:1px solid #2a3648">'
       '<a href="/booking/" style="flex:1;text-align:center;background:#4da6ff;color:#101418;'
       'font-weight:800;padding:12px 6px;border-radius:999px;text-decoration:none">'
       'Get your fixed price</a>'
       '<a href="tel:+441737301428" style="flex:1;text-align:center;background:#18202b;'
       'color:#fff;padding:12px 6px;border-radius:999px;text-decoration:none;'
       'border:1px solid #2a3648">Call 01737 301428</a></div>'
       '<style>@media(min-width:768px){.gat-cta-1229{display:none!important}}'
       '@media(max-width:767.9px){body{padding-bottom:70px}}</style>')

pages = swaps = strips = bars = 0
log = open(UNDO, 'w') if APPLY else None
for d in sorted(os.listdir(ROOT)):
    p = os.path.join(ROOT, d, 'index.html')
    if '-to-' not in d or not os.path.isfile(p):
        continue
    try:
        s = open(p, encoding='utf-8').read()
    except Exception:
        continue
    orig = s
    did = []
    non_airport = not any(k in d for k in AIRPORTY)
    if non_airport:
        n = 0
        for o, nw in HERO_SWAPS:
            if o in s:
                s = s.replace(o, nw)
                n += 1
        if n:
            did.append('hero:%d' % n)
            swaps += n
    if 'gat-steps-1229' not in s:
        m = re.search(r'<h2[^>]*>What.{0,10}s included when you prebook</h2>', s)
        if m:
            s = s[:m.start()] + STEPS + s[m.start():]
            did.append('steps')
            strips += 1
    if 'gat-cta-1229' not in s and '</body>' in s:
        s = s.replace('</body>', BAR + '</body>', 1)
        did.append('bar')
        bars += 1
    if did and s != orig:
        pages += 1
        if APPLY:
            log.write(json.dumps({'path': p, 'did': did}) + '\n')
            open(p, 'w', encoding='utf-8').write(s)
if log:
    log.close()
print(('APPLIED' if APPLY else 'DRY RUN') +
      f': {pages} pages | hero swaps {swaps} | steps strips {strips} | cta bars {bars}')
