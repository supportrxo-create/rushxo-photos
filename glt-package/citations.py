#!/usr/bin/env python3
"""Add a 'Find Rushxo on' citations strip to every rushxo.co.uk footer (once per page)."""
import glob, re

LINKS = [
    ('Yell', 'https://www.yell.com/biz/rushxo-ltd-dartford-11053566/'),
    ('Google Play', 'https://play.google.com/store/apps/details?id=com.rushxo.app&hl=en_GB'),
    ('ThomsonLocal', 'https://www.thomsonlocal.com/search/airport-transfers/bexley-dartford/rushxo/3503510/02088889988'),
    ('192.com', 'https://www.192.com/business/dartford-da1/tour-operators/rushxo-ltd/0ae801bd42cad4f8ce5fdea80256e409a138561a/comp/'),
    ('Endole', 'https://open.endole.co.uk/insight/company/16464640-rushxo-ltd'),
    ('UK Small Business Directory', 'https://www.uksmallbusinessdirectory.co.uk/ref/299233/'),
    ('Noticed', 'https://noticed.uk/listing/rushxo'),
    ('Medium', 'https://medium.com/@support.rxo'),
    ('LinkedIn', 'https://www.linkedin.com/posts/rushxo_accessible-private-hire-for-disabled-and-activity-7509183587158597632-Q4I-/'),
    ('Wanderboat', 'https://wanderboat.ai/local-businesses/united-kingdom/great-britain/rushxo/st_F0US_TD6btAuKxGfPPQ'),
]
items = ' &middot; '.join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in LINKS)
STRIP = ('<div class="rx-citations" style="text-align:center;font-size:.85rem;opacity:.85;'
         'padding:.6rem 1rem;line-height:1.9">Find Rushxo on: ' + items + '</div>')

added = 0
for f in glob.glob('/var/www/rushxo.co.uk/**/*.html', recursive=True):
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'rx-citations' in s or '</footer>' not in s:
        continue
    s = s.replace('</footer>', STRIP + '</footer>', 1)
    open(f, 'w', encoding='utf-8').write(s)
    added += 1
print('citations strip added to', added, 'pages')
