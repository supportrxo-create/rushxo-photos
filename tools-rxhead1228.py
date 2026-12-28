#!/usr/bin/env python3
"""rushxo: link the 8 remaining Category-A orphans that had no topical donor.

These are head/service terms and two Tonbridge routes. Head terms shouldn't be
linked from an arbitrary sibling — they belong on the homepage and on the main
airport hubs, which is where real site structure would have put them.
"""
import os, re, sys, json

ROOT = '/var/www/rushxo.co.uk'
LOG = '/root/px/rxhead1228.json'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

# orphan -> anchor text
TARGETS = [
    ('/airport-transfer.html',      'London airport transfers'),
    ('/airport-taxi.html',          'London airport taxi'),
    ('/city-to-city.html',          'City-to-city transfers'),
    ('/the-city-to-london-city.html','The City to London City Airport'),
    ('/taxi-from-highbury.html',    'Taxi from Highbury'),
    ('/taxi-from-stockwell.html',   'Taxi from Stockwell'),
    ('/tonbridge-to-gatwick-taxi.html',  'Tonbridge to Gatwick Airport taxi'),
    ('/tonbridge-to-heathrow-taxi.html', 'Tonbridge to Heathrow Airport taxi'),
]

# donors: homepage + the main hubs, which are the most linked pages on the site
DONORS = ['index.html', 'airport-transfers.html', 'heathrow-airport-transfers.html',
          'gatwick-airport-transfers.html', 'about.html', 'blog.html', 'contact.html']

BLOCK = ('<section class="wrap rx-rel"><h2>More from Rushxo</h2><ul class="rx-rel-list">%s</ul></section>\n')

if UNDO:
    if not os.path.exists(LOG):
        print('no log'); sys.exit(1)
    for p, orig in json.load(open(LOG)).items():
        if os.path.exists(p):
            open(p, 'w', encoding='utf-8').write(orig)
    print('reverted'); sys.exit(0)

lis = ''.join('<li><a href="%s">%s</a></li>' % (u, a) for u, a in TARGETS)
orig_map = {}
done = []
for d in DONORS:
    path = os.path.join(ROOT, d)
    if not os.path.exists(path):
        continue
    h = open(path, encoding='utf-8', errors='replace').read()
    if '/airport-transfer.html"' in h and 'rx-rel-list' in h:
        continue
    if '<footer' not in h:
        continue
    i = h.find('<footer')
    if 'class="rx-rel-list"' in h:
        h2 = h.replace('</ul></section>', lis + '</ul></section>', 1)
    else:
        h2 = h[:i] + (BLOCK % lis) + h[i:]
    if h2 != h:
        orig_map[path] = h
        done.append(d)
        if APPLY:
            open(path, 'w', encoding='utf-8').write(h2)

print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
print('  orphans linked : %d' % len(TARGETS))
print('  donor pages    : %d  (%s)' % (len(done), ', '.join(done)))
if APPLY:
    json.dump(orig_map, open(LOG, 'w'))
    print('  undo log: %s' % LOG)
