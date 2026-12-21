#!/usr/bin/env python3
"""Roll out 'Book now' (left) + 'WhatsApp us' (right) phone bars and a top-right 'Book now'
to every rushxo template; make sure the WhatsApp handler script is loaded wherever needed."""
import glob, re, os

ROOT = '/var/www/rushxo.co.uk'
BOOK = '/rushxo-booking.html'
GOLD = 'background:#f2c14e!important;color:#0a1a33!important;font-weight:800!important'
WA_JS = '<script src="/assets/rx-wa.js" defer></script>'

BAR_CSS = ('<style id="rx-cta2">'
           '#rx-mq{position:fixed;left:0;right:0;bottom:0;z-index:9999;display:flex;gap:8px;padding:8px;'
           'background:#0b1a2e;box-shadow:0 -4px 14px rgba(0,0,0,.25)}'
           '#rx-mq a{flex:1 1 0;display:flex;align-items:center;justify-content:center;padding:13px 8px;'
           'border-radius:8px;font-weight:800;text-decoration:none;font-size:15px}'
           f'#rx-mq .q{{{GOLD}}}#rx-mq .w{{background:#25D366;color:#fff}}'
           '@media (min-width:769px){#rx-mq{display:none!important}}'
           '@media (max-width:768px){body{padding-bottom:76px}}'
           f'.rx-hbook{{{GOLD};margin-left:auto;padding:10px 18px;border-radius:8px;text-decoration:none;'
           'white-space:nowrap;box-shadow:0 3px 14px rgba(242,193,78,.4)}'
           '.hd .w{display:flex!important;align-items:center!important;gap:12px}'
           # reorder/restyle existing bars
           '.rx-mbar,.mbar{display:flex!important;gap:8px!important}'
           '.rx-mbar a,.mbar a{flex:1 1 0!important;text-align:center!important;justify-content:center}'
           f'.rx-mbar .mb-book,.mbar a.b{{{GOLD}}}'
           f'header.rx-head .btn-gold{{{GOLD};box-shadow:0 3px 14px rgba(242,193,78,.4)}}'
           '</style>')
BAR_HTML = (f'<div id="rx-mq"><a class="q" href="{BOOK}">Book now</a>'
            '<a class="w" href="#" data-w="1" rel="nofollow noopener">WhatsApp us</a></div>')

st = dict(hd=0, rxmbar=0, mbar=0, header=0, wajs=0)
for f in glob.glob(ROOT + '/**/*.html', recursive=True):
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'noindex' in s[:3000] or 'id="rx-cta2"' in s or '</head>' not in s:
        continue
    o = s
    # cruise-style bar: Book now first, WhatsApp second
    s, n = re.subn(r'(<div class="rx-mbar"[^>]*>\s*)(<a class="mb-wa".*?</a>)(\s*)(<a class="mb-book"[^>]*>)\s*Get a fixed price\s*(</a>)',
                   r'\1\4Book now\5\3\2', s, count=1, flags=re.S)
    st['rxmbar'] += n
    # guide-style bar
    s, n = re.subn(r'(<nav class="mbar"[^>]*>\s*)(<a[^>]*data-w="1"[^>]*>.*?</a>)(\s*)(<a class="b"[^>]*>)\s*Book\s*(</a>)',
                   r'\1\4Book now\5\3\2', s, count=1, flags=re.S)
    st['mbar'] += n
    # rx-head header button text
    h = re.search(r'<header class="rx-head">.*?</header>', s, re.S)
    if h and '>Get a fixed price</a>' in h.group(0):
        s = s[:h.start()] + h.group(0).replace('>Get a fixed price</a>', '>Book now</a>', 1) + s[h.end():]
        st['header'] += 1
    # no-header template (.hd): top-right Book now + phone bar
    if '<div class="hd"><div class="w">' in s and 'rx-hbook' not in s:
        s = re.sub(r'(<div class="hd"><div class="w">\s*<a[^>]*>.*?</a>)', rf'\g<1><a class="rx-hbook" href="{BOOK}">Book now</a>',
                   s, count=1, flags=re.S)
        if 'id="rx-mq"' not in s and 'class="rx-mbar"' not in s and 'class="mbar"' not in s:
            s = s.replace('</body>', BAR_HTML + '</body>', 1)
        st['hd'] += 1
    # any page with a WhatsApp button that relies on rx-wa.js
    if ('data-rxw=' in s or 'data-w="1"' in s) and 'rx-wa.js' not in s and '</body>' in s:
        s = s.replace('</body>', WA_JS + '</body>', 1)
        st['wajs'] += 1
    if s != o:
        s = s.replace('</head>', BAR_CSS + '</head>', 1)
        open(f, 'w', encoding='utf-8').write(s)
print(st)
