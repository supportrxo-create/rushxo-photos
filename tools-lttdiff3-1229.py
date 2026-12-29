#!/usr/bin/env python3
"""LTT pass 3: destination-led section order.

LT247 route pages read origin-guide first, then destination-guide. LTT is the
transfers brand, so its pages lead with the destination cluster. Swaps the two
contiguous place-guide clusters inside <main>; a page is only touched when both
clusters are found, whole and adjacent, otherwise it is left exactly as is.
No text changes -- the same blocks in a different order.
"""
import os, re, sys, json

ROOT = '/docker/lutontaxitransfers/html'
LOG = '/root/px/lttdiff3-1229.jsonl'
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

GUIDE_HEADS = ('A little about ', 'Travelling locally in ',
               'Common collection spots in ', 'Drop-off points at ',
               'Airport cars from ',
               'Waiting and parking in ', 'Good to know in ')

import re as _re
HEAD_REWRITES = [
    (_re.compile(r'<h2([^>]*)>Drop-off points at '), r'<h2\1>Where we can set you down at '),
    (_re.compile(r'<h2([^>]*)>Best times to travel</h2>'), r'<h2\1>When to set off</h2>'),
    (_re.compile(r'<h2([^>]*)>Accessibility and stopping rules</h2>'), r'<h2\1>Access, stopping and step-free notes</h2>'),
    (_re.compile(r'<h2([^>]*)>Luggage and vehicle advice</h2>'), r'<h2\1>Bags, boots and which car to pick</h2>'),
    (_re.compile(r'<h2([^>]*)>Frequently asked questions</h2>'), r'<h2\1>Your questions answered</h2>'),
    (_re.compile(r'<h2([^>]*)>More routes from '), r'<h2\1>Other journeys from '),
]

def rework(h):
    m = re.search(r'<h1[^>]*>Taxi from (.+?) to (.+?)</h1>', h)
    if not m:
        return None
    a, b = m.group(1).strip(), m.group(2).strip()
    if not a or not b or a == b:
        return None
    ms = re.search(r'<main[\s>]', h)
    if not ms:
        return None
    start = ms.start()
    me = re.search(r'</main>|<footer[\s>]|</body>', h[start:])
    if not me:
        return None
    end = start + me.start()
    main = h[start:end]
    # h2 chunk boundaries inside main
    pos = [x.start() for x in re.finditer(r'<h2[^>]*>', main)]
    if not pos:
        return None
    chunks = []
    for i, s in enumerate(pos):
        e = pos[i + 1] if i + 1 < len(pos) else len(main)
        head = re.match(r'<h2[^>]*>([^<]*)', main[s:e]).group(1)
        chunks.append((s, e, head))
    def cluster(place):
        idx = [i for i, (_, _, head) in enumerate(chunks)
               if any(head == g + place for g in GUIDE_HEADS)]
        if not idx or idx != list(range(idx[0], idx[-1] + 1)):
            return None
        return idx[0], idx[-1]
    ca, cb = cluster(a), cluster(b)
    if not ca or not cb:
        return None
    if ca[1] + 1 != cb[0]:   # must be adjacent, origin first
        return None
    sa, ea = chunks[ca[0]][0], chunks[ca[1]][1]
    sb, eb = chunks[cb[0]][0], chunks[cb[1]][1]
    new_main = main[:sa] + main[sb:eb] + main[sa:ea] + main[eb:]
    if len(new_main) != len(main):
        return None
    return h[:start] + new_main + h[end:]

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
done = skipped = 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='replace').read()
        out = rework(h)
        base = out if out else h
        rew = base
        for rx, rep in HEAD_REWRITES:
            rew = rx.sub(rep, rew)
        out = rew
        if out and out != h:
            done += 1
            if APPLY:
                logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
                open(p, 'w', encoding='utf-8').write(out)
        else:
            skipped += 1
print('%s: %d pages changed (reorder and/or headings), %d left as-is'
      % ('APPLIED' if APPLY else 'DRY RUN', done, skipped))
if logfh:
    logfh.close()
