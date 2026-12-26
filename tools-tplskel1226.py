#!/usr/bin/env python3
# tplskel1226: group GLT pages by template (body section/class fingerprint), print count + compact layout skeleton of one sample each.
import os, re, sys, collections
R = sys.argv[1] if len(sys.argv) > 1 else '/docker/getlondontransfer/html'
N = int(sys.argv[2]) if len(sys.argv) > 2 else 8
groups = collections.defaultdict(list)
tag = re.compile(r'<(section|nav|header|footer|main|aside|div|table|form)\b([^>]*)>', re.I)
def fp(h):
    b = h[h.find('<body'):]
    out = []
    for m in tag.finditer(b):
        c = re.search(r'class="([^"]*)"', m.group(2))
        if m.group(1).lower() != 'div' or c:
            k = m.group(1).lower() + ('.' + c.group(1).split()[0] if c else '')
            if k not in out: out.append(k)
    return out
for dp, dn, fn in os.walk(R):
    dn[:] = [d for d in dn if not d.startswith('.')]
    for f in fn:
        if not f.endswith('.html') or '.bak' in f: continue
        p = os.path.join(dp, f)
        try: h = open(p, encoding='utf-8', errors='ignore').read()
        except: continue
        k = tuple(fp(h)[:25])
        groups[k].append(p)
for k, ps in sorted(groups.items(), key=lambda x: -len(x[1]))[:N]:
    print('==== TEMPLATE pages=%d sample=%s' % (len(ps), ps[0].replace(R, '')))
    print(' > '.join(k)[:900])
