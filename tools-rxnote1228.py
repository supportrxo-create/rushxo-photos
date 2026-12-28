#!/usr/bin/env python3
"""rushxo: add the independence note to live hotel pages the first pass missed.

First pass anchored on <p class="co">Rushxo is a TfL-approved...</p>; pages using a
different footer were skipped. This falls back to inserting before <footer.
Only touches pages that return 200 (redirect sources are pointless to edit).
"""
import os, re, sys, json

ROOT = '/var/www/rushxo.co.uk'
STAT = '/root/px/hotelstat.txt'
LOG = '/root/px/rxnote1228.json'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

NOTE = ('<p class="co" style="opacity:.75;font-size:.9em">Independent private hire operator. '
        'Hotel and venue names are used only to describe destinations we drive to; '
        'we are not affiliated with, endorsed by or acting for them.</p>')

if UNDO:
    if not os.path.exists(LOG):
        print('no log'); sys.exit(1)
    for p, o in json.load(open(LOG)).items():
        if os.path.exists(p):
            open(p, 'w', encoding='utf-8').write(o)
    print('reverted'); sys.exit(0)

live = []
for line in open(STAT):
    parts = line.split(None, 1)
    if len(parts) == 2 and parts[0] == '200':
        live.append(parts[1].strip())

orig, added, skipped = {}, 0, 0
for f in live:
    path = os.path.join(ROOT, f)
    if not os.path.exists(path):
        continue
    h = open(path, encoding='utf-8', errors='replace').read()
    if 'not affiliated with' in h:
        continue
    if '<footer' not in h:
        skipped += 1; continue
    i = h.find('<footer')
    h2 = h[:i] + NOTE + '\n' + h[i:]
    orig[path] = h
    added += 1
    if APPLY:
        open(path, 'w', encoding='utf-8').write(h2)

print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
print('  live hotel pages      : %d' % len(live))
print('  notes added this pass : %d' % added)
print('  no <footer> anchor    : %d' % skipped)
if APPLY:
    json.dump(orig, open(LOG, 'w'))
    print('  undo log: %s' % LOG)
