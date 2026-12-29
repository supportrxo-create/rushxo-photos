#!/usr/bin/env python3
"""GAT: the 17 orphan routes whose twins are also orphans get linked from the
destinations hub, and each pair is cross-linked to its twin."""
import os, re, sys, json, html as H

ROOT = '/docker/gatwick-airporttaxis/site'
AUD = '/root/px/gat.json'
LOG = '/root/px/gathub1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
HUB = '/gatwick-airport-destinations/'

if UNDO:
    n = 0
    for line in open(LOG, encoding='utf-8'):
        r = json.loads(line)
        if os.path.exists(r['p']):
            open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

aud = json.load(open(AUD))
live = set(aud['live'])

def path_of(u):
    p = os.path.join(ROOT, u.strip('/'), 'index.html')
    return p if os.path.exists(p) else None

def title_of(u):
    p = path_of(u)
    if not p:
        return u
    m = re.search(r'<title>([^<|]*)', open(p, encoding='utf-8', errors='replace').read())
    return m.group(1).strip() if m else u

# remaining orphans = live pages still without the gat-rel block as target
hubp = path_of(HUB)
hub = open(hubp, encoding='utf-8', errors='replace').read()
left = []
for u in aud['orphans']:
    if u.strip('/').startswith(('admin', '404')):
        continue
    found = False
    # cheap check: grep across site was done by the linker; here just test hub + twin
    # a page is "left" if no file on disk links it yet
    rc = os.popen("grep -rl 'href=\"%s\"' --include=index.html %s 2>/dev/null | head -1" % (u, ROOT)).read().strip()
    if not rc:
        left.append(u)
print('still unlinked orphans: %d' % len(left))

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
def save(p, o):
    if APPLY:
        logfh.write(json.dumps({'p': p, 'o': o}) + '\n'); logfh.flush()

# 1. hub section
items = ''.join('<li><a href="%s">%s</a></li>' % (u, H.escape(title_of(u))) for u in sorted(left))
if items and '<footer' in hub and 'gat-longdist' not in hub:
    block = ('<section class="wrap gat-longdist"><h2>Long-distance Gatwick connections</h2>'
             '<ul>%s</ul></section>\n' % items)
    i = hub.find('<footer')
    out = hub[:i] + block + hub[i:]
    save(hubp, hub)
    if APPLY:
        open(hubp, 'w', encoding='utf-8').write(out)
    print('hub gains %d links' % len(left))

# 2. cross-link each pair A<->B
pairs = 0
for u in left:
    m = re.match(r'^/(.*)-to-gatwick(?:-airport)?-taxi/$', u)
    tw = None
    if m:
        for c in ('/gatwick-airport-to-%s-taxi/' % m.group(1), '/gatwick-to-%s-taxi/' % m.group(1)):
            if c in live:
                tw = c; break
    else:
        m2 = re.match(r'^/gatwick(?:-airport)?-to-(.*)-taxi/$', u)
        if m2:
            for c in ('/%s-to-gatwick-airport-taxi/' % m2.group(1), '/%s-to-gatwick-taxi/' % m2.group(1)):
                if c in live:
                    tw = c; break
    if not tw:
        continue
    p = path_of(u)
    if not p:
        continue
    h = open(p, encoding='utf-8', errors='replace').read()
    if 'href="%s"' % tw in h or '<footer' not in h:
        continue
    blk = ('<section class="wrap gat-rel"><h2>Coming the other way</h2>'
           '<ul><li><a href="%s">%s</a></li></ul></section>\n' % (tw, H.escape(title_of(tw))))
    i = h.find('<footer')
    out = h[:i] + blk + h[i:]
    save(p, h)
    if APPLY:
        open(p, 'w', encoding='utf-8').write(out)
    pairs += 1
print('pair cross-links added: %d' % pairs)
print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
if logfh:
    logfh.close()
