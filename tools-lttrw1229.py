#!/usr/bin/env python3
"""LTT pass 4: replace the per-place guide prose with DeepSeek rewrites.

Pack files lttrw/batch*.json map "Place||Heading " -> rewritten paragraph.
For each LTT page, each matching section (from its <h2>Heading Place</h2> to
the next <h2>/<footer/</main>) has its body replaced by <p>rewrite</p>.
Validation per section before replacing: every A-road/M-road token and every
number in the rewrite must already appear in the original body (or the heading),
otherwise that section is skipped and counted. Undo log lttrw1229.jsonl.
"""
import os, re, sys, json, glob, html as H

ROOT = '/docker/lutontaxitransfers/html'
LOG = '/root/px/lttrw1229.jsonl'
PACKDIR = '/root/px/lttrw'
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

pack = {}
for f in glob.glob(os.path.join(PACKDIR, 'batch*.json')):
    pack.update(json.load(open(f, encoding='utf-8')))
# normalise keys: "Place||Heading" with no trailing space
pack = {re.sub(r'\s+\|\|\s*', '||', k).strip(): v for k, v in pack.items()}
print('pack sections: %d' % len(pack))

TOKEN = re.compile(r'\b(?:[ABM]\d+\w*|\d+)\b')

def tokens(s):
    return set(TOKEN.findall(H.unescape(s)))

def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
             .replace('&amp;amp;', '&amp;'))

sec_rx = re.compile(r'<h2([^>]*)>((?:A little about|Travelling locally in|Airport cars from|Waiting and parking in) )([^<]+)</h2>')

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
pages = reps = vetoed = 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='replace').read()
        out = []
        pos = 0
        changed = 0
        for m in sec_rx.finditer(h):
            head, place = m.group(2), m.group(3).strip()
            key = '%s||%s' % (place, head.strip())
            new = pack.get(key)
            if not new:
                continue
            end = re.search(r'<h2|<footer|</main', h[m.end():])
            send = m.end() + (end.start() if end else 0)
            body = h[m.end():send]
            # validation: no new road/number tokens
            if not tokens(new) <= (tokens(body) | tokens(place)):
                vetoed += 1
                continue
            out.append(h[pos:m.end()])
            out.append('<p>' + esc(new) + '</p>')
            pos = send
            changed += 1
        if changed:
            out.append(h[pos:])
            nh = ''.join(out)
            pages += 1; reps += changed
            if APPLY:
                logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
                open(p, 'w', encoding='utf-8').write(nh)

print('%s: %d pages, %d sections replaced, %d vetoed by fact-check'
      % ('APPLIED' if APPLY else 'DRY RUN', pages, reps, vetoed))
if logfh:
    logfh.close()
