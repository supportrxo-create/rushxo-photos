#!/usr/bin/env python3
"""GAT: link the 107 orphaned reverse route pages from topical donors.

Unlike the retracted rushxo attempt, this works from the HTTP-verified audit
(/root/px/gat.json): every orphan here returns 200 and genuinely has no inbound
link. Donors, in order:
  1. the orphan's own direction twin (gatwick-airport-to-X / gatwick-to-X)
  2. live pages sharing the orphan's rarest slug token
Each orphan gains up to 3 inbound links; no donor page gains more than 4.
"""
import os, re, sys, json, collections, html as H

ROOT = '/docker/gatwick-airporttaxis/site'
AUD = '/root/px/gat.json'
LOG = '/root/px/gatorph1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
MAX_IN, MAX_OUT = 3, 4

if UNDO:
    n = 0
    if os.path.exists(LOG):
        for line in open(LOG, encoding='utf-8'):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if os.path.exists(r['p']):
                open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

aud = json.load(open(AUD))
live = set(aud['live'])
orphans = [u for u in aud['orphans'] if not u.strip('/').startswith(('admin', '404'))]

def path_of(u):
    rel = u.strip('/')
    p = os.path.join(ROOT, rel, 'index.html')
    if os.path.exists(p):
        return p
    p2 = os.path.join(ROOT, rel + '.html')
    return p2 if os.path.exists(p2) else None

STOP = set('''to the a of and taxi taxis transfer transfers airport airports gatwick
from london car cars service price fare html index taxi'''.split())

def tokens(u):
    return [t for t in re.split(r'[^a-z0-9]+', u.lower()) if t and t not in STOP and len(t) > 2]

df = collections.Counter()
tok_index = collections.defaultdict(list)
donor_pool = [u for u in live if u not in set(orphans) and path_of(u)]
for u in donor_pool:
    for t in set(tokens(u)):
        df[t] += 1
        tok_index[t].append(u)

def title_of(p):
    m = re.search(r'<title>([^<|]*)', open(p, encoding='utf-8', errors='replace').read())
    return m.group(1).strip() if m else ''

added = collections.defaultdict(list)
per_donor = collections.Counter()
no_donor = []
for o in sorted(orphans):
    base = o.strip('/')
    m = re.match(r'^(.*)-to-gatwick(?:-airport)?-taxi$', base)
    cands = []
    if m:
        x = m.group(1)
        for tw in ('/gatwick-airport-to-%s-taxi/' % x, '/gatwick-to-%s-taxi/' % x, '/gatwick-to-%s/' % x):
            if tw in live and tw not in set(orphans) and per_donor[tw] < MAX_OUT:
                cands.append(tw)
    ts = sorted(set(tokens(o)), key=lambda t: df[t])
    for t in ts[:3]:
        if df[t] > 300:
            continue
        for u in tok_index[t]:
            if u != o and u not in cands and per_donor[u] < MAX_OUT:
                cands.append(u)
            if len(cands) >= MAX_IN + 4:
                break
        if len(cands) >= MAX_IN + 4:
            break
    if not cands:
        no_donor.append(o)
        continue
    p = path_of(o)
    anchor = title_of(p) if p else base.replace('-', ' ').title()
    for u in cands[:MAX_IN]:
        added[u].append((o, anchor))
        per_donor[u] += 1

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
BLOCK = '<section class="wrap gat-rel"><h2>Related transfers</h2><ul>%s</ul></section>\n'
donors_done = 0
for u, items in added.items():
    p = path_of(u)
    if not p:
        continue
    h = open(p, encoding='utf-8', errors='replace').read()
    i = h.find('<footer')
    if i < 0:
        continue
    lis = ''.join('<li><a href="%s">%s</a></li>' % (o, H.escape(a)) for o, a in items
                  if 'href="%s"' % o not in h)
    if not lis:
        continue
    if 'class="wrap gat-rel"' in h:
        out = h.replace('</ul></section>', lis + '</ul></section>', 1)
    else:
        out = h[:i] + (BLOCK % lis) + h[i:]
    donors_done += 1
    if APPLY:
        logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
        open(p, 'w', encoding='utf-8').write(out)

linked = {o for items in added.values() for o, _ in items}
print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
print('  orphans (live, real)   : %d' % len(orphans))
print('  gained inbound links   : %d' % len(linked))
print('  no donor found         : %d  %s' % (len(no_donor), [x for x in no_donor[:4]]))
print('  donor pages edited     : %d' % donors_done)
if logfh:
    logfh.close()
    print('  undo log: %s' % LOG)
