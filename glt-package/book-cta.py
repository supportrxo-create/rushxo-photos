#!/usr/bin/env python3
"""Phone: 'Book now' left of 'WhatsApp us' in the bottom bar + 'Book now' top-right in the header.
Desktop: make the header 'Book your taxi' button clearly visible (dark text on bright gold)."""
import glob, re

ROOT = '/var/www/rushxo.co.uk'
CSS = ('<style id="rx-cta">'
       'header.h .btn.gb,nav.m .btn.gb{background:#f2c14e!important;color:#0a1a33!important;font-weight:800!important;'
       'border:0!important;box-shadow:0 3px 14px rgba(242,193,78,.45)!important;text-shadow:none!important}'
       'header.h .btn.gb:hover,nav.m .btn.gb:hover{background:#ffd36b!important}'
       '.rx-mbook{display:none}'
       '@media (max-width:768px){.rx-mbook{display:inline-block;margin-left:auto;background:#f2c14e;color:#0a1a33!important;'
       'font-weight:800;font-size:14px;padding:9px 14px;border-radius:8px;text-decoration:none;white-space:nowrap;'
       'box-shadow:0 2px 10px rgba(242,193,78,.4)}header.h .wrap{display:flex;align-items:center;gap:10px}}'
       '#rx-mq .q{background:#f2c14e!important;color:#0a1a33!important}'
       '</style>')

hdr = bar = 0
for f in glob.glob(ROOT + '/*.html'):
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'id="rx-cta"' in s:
        continue
    o = s
    m = re.search(r'<a[^>]*href="([^"]+)"[^>]*>\s*Book your taxi\s*</a>', s)
    book = m.group(1) if m else '/rushxo-booking.html'
    # bottom bar: 'Get a fixed fare' -> 'Book now' (left of WhatsApp us)
    if 'id="rx-mq"' in s:
        s2 = re.sub(r'(<div id="rx-mq"><a class="q" href=")[^"]*("[^>]*>)Get a fixed fare(</a>)',
                    rf'\g<1>{book}\g<2>Book now\g<3>', s, count=1)
        if s2 != s:
            s = s2
            bar += 1
    # header: phone-only Book now, top right (after the logo link)
    if '<header class="h">' in s and 'rx-mbook' not in s:
        s2 = re.sub(r'(<header class="h"><div class="wrap">\s*<a class="logo".*?</a>)',
                    rf'\g<1><a class="rx-mbook" href="{book}">Book now</a>', s, count=1, flags=re.S)
        if s2 != s:
            s = s2
            hdr += 1
    if s != o or '<header class="h">' in s:
        s = s.replace('</head>', CSS + '</head>', 1)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
print('bottom bar Book now:', bar, '| header phone Book now:', hdr)
