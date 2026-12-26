#!/usr/bin/env python3
# wfcgatfix1226: fix Heathrow data copied onto Woodford Gatwick pages.
#  1. "Where we drop you at Gatwick" list of Terminals 2/3/4/5 -> North Terminal / South Terminal.
#  2. Five pages with a Heathrow route/distance/time in the spec table -> correct Gatwick values
#     (replaced everywhere the old route string appears on the page).
# Dry by default; --apply writes; backup /root/px/wfcgatfix1226.tgz
import re, glob, os, sys, tarfile
ROOT = '/var/www/woodfordchauffeurcars.co.uk'
APPLY = '--apply' in sys.argv
NEWLIST = '<li>North Terminal</li><li>South Terminal</li>'
FIX = {
 'epsom-to-gatwick-taxi':      ('M25 → M4', 'A217 → M25 J8 → M23', '15 miles', '25-40 min'),
 'folkestone-to-gatwick-taxi': ('M20 → M25 → M4', 'M20 → M26 → M25 J5-7 → M23', '70 miles', '75-100 min'),
 'gravesend-to-gatwick-taxi':  ('A2 → A282 Dartford Crossing → M25 → M4', 'A2 → M25 J2-7 → M23', '45 miles', '50-70 min (rush hour 1h30)'),
 'weybridge-to-gatwick-taxi':  ('A317 → M25 J10-15 → M4', 'A317 → M25 J11-7 → M23', '25 miles', '35-50 min (up to 1h15 at rush hour)'),
 'woking-to-gatwick-taxi':     ('M25 → M4', 'A320 → M25 J11-7 → M23', '30 miles', '40-55 min'),
}
changed = []
lists = 0
for p in sorted(glob.glob(f'{ROOT}/*gatwick*.html')):
    h = open(p, encoding='utf-8', errors='surrogateescape').read()
    new = h
    new, n = re.subn(r'(Where we drop you at Gatwick</h2>\s*<ul[^>]*>)\s*(?:<li>Terminal [2-5]</li>\s*){2,4}', r'\1' + NEWLIST, new)
    if n:
        lists += 1
        new = new.replace('We drop you at the departures area of your terminal.', 'We drop you at the departures forecourt of the North or South Terminal. Check your airline\u2019s terminal before you travel; a free shuttle train links the two.')
    slug = os.path.basename(p)[:-5]
    if slug in FIX:
        old_r, r, d, t = FIX[slug]
        for v in (old_r, old_r.replace('→', '&rarr;')):
            new = new.replace(v, r)
        new = re.sub(r'(Distance\s*</[^>]+>\s*<[^>]+>\s*)[^<]+', lambda m: m.group(1) + d, new, count=1)
        new = re.sub(r'(Journey time\s*</[^>]+>\s*<[^>]+>\s*)[^<]+', lambda m: m.group(1) + t, new, count=1)
        new = new.replace('Journey typically 25-40 min, up to 1h at rush hour', 'Journey typically 35-50 min, up to 1h15 at rush hour')
        new = new.replace('M25 J10-15', 'M25 J11-7')
        if slug == 'weybridge-to-gatwick-taxi':
            new = new.replace('Allow 50–80 minutes, stretching to two hours at peak.', 'Allow 35–50 minutes, stretching to about 75 minutes at peak.')
            new = new.replace('Around 50 to 80 minutes via the A317, A245 and M25 anti-clockwise to the M23. Weekday peaks can push it to two hours.',
                              'Around 35 to 50 minutes via the A317 and the M25 anti-clockwise to the M23. Weekday peaks can push it to about 75 minutes.')
            new = new.replace('On a 7am flight, leave Weybridge by 3:30am.', 'On a 7am flight, leave Weybridge by about 4:30am.')
        print('route fixed', slug)
    if new != h: changed.append((p, new))
print('terminal lists fixed', lists, 'files changed', len(changed), 'APPLIED' if APPLY else 'DRY')
if APPLY:
    with tarfile.open('/root/px/wfcgatfix1226.tgz', 'w:gz') as tf:
        for p, _ in changed: tf.add(p, arcname=os.path.basename(p))
    for p, n in changed: open(p, 'w', encoding='utf-8', errors='surrogateescape').write(n)
