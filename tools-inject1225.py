#!/usr/bin/env python3
"""Inject audience calculators (lug/layover/cruise blocks) into site pages.

Run on the VPS as:  python3 tools-inject1225.py
Expects block files beside it (lug1225.html, layover1225.html, cruise1225.html).
Each block carries its own marker comment; pages already holding the marker are skipped.
CTA links are built from each page's own wa.me / tel: links so phone lines stay per-site.
Backups go to /root/px/inject1225/.
"""
import re, os, glob, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
BK = '/root/px/inject1225'
os.makedirs(BK, exist_ok=True)

CORP = [
    '/docker/getlondontransfer/html/event-taxi-booking-corporate.html',
    '/docker/lutontaxitransfers/html/services/corporate-and-executive-travel/index.html',
    '/docker/heathrowlicensedtaxis/html/heathrow-executive-taxis/index.html',
    '/docker/heathrowlicensedtaxis/html/corporate-heathrow-taxis/index.html',
    '/var/www/rushxo.co.uk/corporate-taxi-service-london.html',
    '/var/www/rushxo.co.uk/corporate-airport-transfer-southampton.html',
    '/var/www/taxionthego.co.uk/corporate-travel/index.html',
    '/var/www/woodfordchauffeurcars.co.uk/corporate.html',
]
LAYOVER = [
    '/docker/getlondontransfer/html/heathrow-airport-transfers.html',
    '/docker/getlondontransfer/html/gatwick-airport-transfers.html',
    '/docker/getlondontransfer/html/stansted-airport-transfers.html',
    '/docker/getlondontransfer/html/luton-airport-transfers.html',
]
CRUISE = sorted(set(
    glob.glob('/docker/getlondontransfer/html/*southampton*.html') +
    glob.glob('/docker/getlondontransfer/html/*cruise*.html') +
    glob.glob('/var/www/rushxo.co.uk/*southampton*.html') +
    glob.glob('/var/www/rushxo.co.uk/*cruise*.html')
))

JOBS = [
    ('lug1225.html', '<!--lugcalc1225-->', CORP,
     'Confirm availability on WhatsApp', 'Get a fixed corporate quote'),
    ('layover1225.html', '<!--layover1225-->', LAYOVER,
     'Plan my layover transfer on WhatsApp', 'Book a layover transfer — call us'),
    ('cruise1225.html', '<!--cruise1225-->', CRUISE,
     'Get a cruise quote on WhatsApp', 'Book a ship-safe transfer — call us'),
]

BTN = {'<!--lugcalc1225-->': 'lgb', '<!--layover1225-->': 'lyb', '<!--cruise1225-->': 'czb'}

for blockfile, mark, pages, watxt, teltxt in JOBS:
    bp = os.path.join(HERE, blockfile)
    if not os.path.exists(bp):
        print('NOBLOCK', blockfile); continue
    block = open(bp, encoding='utf-8').read()
    cls = BTN[mark]
    for p in pages:
        if not os.path.exists(p):
            print('MISS', p); continue
        s = open(p, encoding='utf-8', errors='replace').read()
        if mark in s:
            print('SKIP', p); continue
        m = re.search(r'https://wa\.me/(\d+)', s)
        t = re.search(r'href="tel:([^"]+)"', s)
        cta = ''
        if m:
            cta += ('<a class="%s" href="https://wa.me/%s?text=Hi%%2C%%20I%%27d%%20like%%20a%%20fixed%%20quote"'
                    ' target="_blank" rel="noopener">%s</a>' % (cls, m.group(1), watxt))
        if t:
            cta += '<a class="%s" href="tel:%s">%s</a>' % (cls, t.group(1), teltxt)
        blk = block.replace('__CTA__', cta)
        i = s.rfind('</body>')
        if i < 0:
            print('NOBODY', p); continue
        shutil.copy2(p, os.path.join(BK, p.replace('/', '_')))
        open(p, 'w', encoding='utf-8').write(s[:i] + blk + s[i:])
        print('OK', mark, p, 'wa' if m else '-', 'tel' if t else '-')
print('INJECT_DONE')
