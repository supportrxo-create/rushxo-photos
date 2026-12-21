#!/usr/bin/env python3
"""White banner text on all rushxo pages; full-width banner content on the narrow
route template (.hero .bg + .in max-width:660px)."""
import glob

WHITE = ('.hero p,.hero li,.hero .lead,.hero span:not(.sep){color:#fff!important}'
         '.hero a:not(.btn){color:#fff}')
WIDE = ('.hero .in{max-width:none!important}'
        '.hero .lead,.hero p{max-width:none!important}'
        '.hero .bg:after{background:linear-gradient(180deg,rgba(8,23,45,.90),rgba(8,23,45,.84))!important}'
        '.hero .rx-photo{max-width:900px!important;margin:1.4rem 0!important}')

white = wide = 0
for f in glob.glob('/var/www/rushxo.co.uk/*.html'):
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'class="hero"' not in s or 'rx-hero-fix' in s or '</head>' not in s:
        continue
    css = WHITE
    if '.hero .bg{' in s:
        css += WIDE
        wide += 1
    s = s.replace('</head>', '<style id="rx-hero-fix">' + css + '</style></head>', 1)
    open(f, 'w', encoding='utf-8').write(s)
    white += 1
print('white banner text on', white, 'pages | full-width banner on', wide, 'pages')
