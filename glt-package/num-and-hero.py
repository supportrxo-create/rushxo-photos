#!/usr/bin/env python3
"""1) Remove the 020 8888 9988 number from visible rushxo content.
2) Route pages: use the page's own photo as the banner background (instead of the
generic one), drop the duplicate inline photo, even dark overlay for full-width text."""
import glob, re

ROOT = '/var/www/rushxo.co.uk'
num = hero = 0
OVERLAY = ('/*rx-hero-v4*/.hero{min-height:0!important}'
           '.hero .heroimg i{background:linear-gradient(180deg,rgba(8,23,45,.80),rgba(8,23,45,.90))!important}'
           '.hero .heroimg img{width:100%!important;height:100%!important;object-fit:cover!important}')

for f in glob.glob(ROOT + '/*.html'):
    s = open(f, encoding='utf-8', errors='ignore').read()
    o = s
    # 1) number
    s = s.replace('Book on WhatsApp at +44 20 8888 9988.', 'Book on WhatsApp.')
    s = s.replace(' at +44 20 8888 9988', '')
    s = re.sub(r'<a class="tel" href="tel:\+442088889988">Call 020 8888 9988</a>', '', s)
    s = re.sub(r'href="https://wa\.me/442088889988[^"]*"', 'href="#" data-rxw="0"', s)
    if s != o:
        num += 1
    # 2) hero background swap on the route template pages
    if '/*rx-hero-v3*/' in s:
        m = re.search(r'<img class="rx-photo" src="([^"]+)"[^>]*>', s)
        if m:
            src = m.group(1)
            s = re.sub(r'(<div class="heroimg">.*?<img src=")[^"]*(")', rf'\g<1>{src}\g<2>', s, count=1, flags=re.S)
            s = s.replace(m.group(0), '', 1)
        s = s.replace('/*rx-hero-v3*/.hero .heroimg{display:none!important}.hero{min-height:0!important}', OVERLAY)
        hero += 1
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)

left = sum(1 for f in glob.glob(ROOT + '/*.html')
           if '8888 9988' in open(f, encoding='utf-8', errors='ignore').read())
print('number removed from', num, 'pages | visible-text left on', left, 'pages | banners swapped', hero)
