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


import glob
targets=glob.glob(ROOT+'/school/**/*.html',recursive=True)+[ROOT+'/southampton-cruise-transfers.html']
n=0
for f in targets:
    s=open(f,encoding='utf-8',errors='ignore').read()
    if 'id="rx-mq"' in s or '</body>' not in s: continue
    s=s.replace('</body>',BAR_HTML+('' if 'rx-wa.js' in s else WA_JS)+'</body>',1)
    if 'id="rx-cta2"' not in s: s=s.replace('</head>',BAR_CSS+'</head>',1)
    open(f,'w',encoding='utf-8').write(s); n+=1
print('bar added to',n,'pages')
