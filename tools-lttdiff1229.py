#!/usr/bin/env python3
"""LTT: differentiate lutontaxitransfers.co.uk from lutontaxi247.com.

The two are different companies, but their route pages are 98-99% identical
text from one shared template. This rewrites LTT's repeated structural language
-- titles, H1 pattern, every templated heading, the meta-description opening and
two stock phrases -- while leaving every fact (places, miles, minutes, fares)
exactly as published. LT247 keeps the original wording, so the brands diverge.
"""
import os, re, sys, json

ROOT = '/docker/lutontaxitransfers/html'
LOG = '/root/px/lttdiff1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
SKIP = {'booking-logs', 'node_modules', '.git'}

if UNDO:
    n = 0
    for line in open(LOG, encoding='utf-8'):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if os.path.exists(r['p']):
            open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

# (pattern, replacement) applied in order; place names survive via capture
RULES = [
    # title + og:title: "A to B Taxi | Fixed Fare, Meet & Greet |" -> new shape
    (re.compile(r'<title>([^<|]+?) to ([^<|]+?) Taxi \| Fixed Fare, Meet &amp; Greet \|'),
     r'<title>Taxi from \1 to \2 &ndash; Fixed Price Private Hire |'),
    (re.compile(r'(content=")([^"|]+?) to ([^"|]+?) Taxi \| Fixed Fare, Meet &amp; Greet \|'),
     r'\1Taxi from \2 to \3 &ndash; Fixed Price Private Hire |'),
    # H1 "A to B Taxi" -> "Taxi from A to B"
    (re.compile(r'<h1([^>]*)>([^<]+?) to ([^<]+?) Taxi</h1>'),
     r'<h1\1>Taxi from \2 to \3</h1>'),
    # headings
    (re.compile(r'<h2([^>]*)>Picking up in '), r'<h2\1>Where we collect you in '),
    (re.compile(r'<h2([^>]*)>Arriving at '), r'<h2\1>Your drop-off at '),
    (re.compile(r'<h2([^>]*)>About '), r'<h2\1>A little about '),
    (re.compile(r'<h2([^>]*)>Getting around '), r'<h2\1>Travelling locally in '),
    (re.compile(r'<h2([^>]*)>Pickup points in '), r'<h2\1>Common collection spots in '),
    (re.compile(r'<h2([^>]*)>Airport runs from '), r'<h2\1>Airport cars from '),
    (re.compile(r'<h2([^>]*)>Parking and waiting in '), r'<h2\1>Waiting and parking in '),
    (re.compile(r'<h2([^>]*)>Local tips for '), r'<h2\1>Good to know in '),
    (re.compile(r'<h2([^>]*)>Route map: '), r'<h2\1>The route: '),
    (re.compile(r'<h2([^>]*)>What(?:\u2019|&rsquo;|&#8217;|\')s included when you prebook</h2>'),
     r'<h2\1>Everything that comes with your booking</h2>'),
    (re.compile(r'<h2([^>]*)>Why prebook instead of hailing on the day\?</h2>'),
     r'<h2\1>Why book ahead rather than chance it on the day\?</h2>'),
    (re.compile(r': local guide</h2>'), r' &mdash; the local picture</h2>'),
    (re.compile(r': local guide</h3>'), r' &mdash; the local picture</h3>'),
    # stock phrases (meta description, og, lede, body)
    (re.compile(r'Private taxi from '), r'Pre-booked private hire from '),
    (re.compile(r'at a fixed pre-agreed fare'), r'with the price agreed before you travel'),
]

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
done = untouched = 0
subs_total = 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='replace').read()
        out = h
        n = 0
        for rx, rep in RULES:
            out, k = rx.subn(rep, out)
            n += k
        if n and out != h:
            done += 1; subs_total += n
            if APPLY:
                logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
                open(p, 'w', encoding='utf-8').write(out)
        else:
            untouched += 1

print('%s: %d pages reworded (%d replacements), %d untouched'
      % ('APPLIED' if APPLY else 'DRY RUN', done, subs_total, untouched))
if logfh:
    logfh.close()
    print('undo log: %s' % LOG)
