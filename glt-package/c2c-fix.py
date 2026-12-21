#!/usr/bin/env python3
"""Merge unlinked *-to-* route pages into rushxo city-to-city hub, update counts."""
import re, shutil, time

HUB = '/var/www/rushxo.co.uk/city-to-city-transfers.html'
MISSING = '/tmp/c2c-missing.txt'

def disp(seg):
    out = []
    for w in seg.split('-'):
        if re.fullmatch(r'[a-z]{1,2}\d{1,2}[a-z]?', w):
            out.append(w.upper())
        elif w in ('st','upon','on','under','the','and','of','in'):
            out.append(w if out else w.capitalize())
        else:
            out.append(w.capitalize())
    return ' '.join(out)

slugs = [l.strip() for l in open(MISSING) if l.strip()]
add = {}
for s in slugs:
    base = re.sub(r'\.html$','',s)
    base = re.sub(r'-(taxi|transfer|transfers)$','',base)
    if '-to-' not in base: continue
    o, d = base.split('-to-', 1)
    add.setdefault(disp(o), []).append((s, disp(o)+' to '+disp(d)))

html = open(HUB, encoding='utf-8', errors='ignore').read()
shutil.copy(HUB, HUB+'.bak-c2c-'+time.strftime('%Y%m%d'))

GRP = re.compile(r'<h3 class="grp">From (.+?) <span class="cnt">\((\d+)\)</span></h3><ul class="rl">(.*?)</ul>', re.S)
groups = {}
spans = []
for m in GRP.finditer(html):
    groups[m.group(1)] = m.group(3)
    spans.append((m.start(), m.end()))
if not spans:
    print('NO GROUPS FOUND'); raise SystemExit(1)

for origin, items in add.items():
    cur = groups.get(origin, '')
    have = set(re.findall(r'href="/([^"]+)"', cur))
    for slug, label in items:
        if slug not in have:
            cur += f'<li><a href="/{slug}">{label}</a></li>'
    groups[origin] = cur

def block(origin):
    body = groups[origin]
    n = body.count('<li')
    return f'<h3 class="grp">From {origin} <span class="cnt">({n})</span></h3><ul class="rl">{body}</ul>'

new_block = ''.join(block(o) for o in sorted(groups, key=str.lower))
html = html[:spans[0][0]] + new_block + html[spans[-1][1]:]

total = sum(groups[o].count('<li') for o in groups)
html = re.sub(r'(Transfers to UK cities and towns \()\d+(\))', r'\g<1>'+str(total)+r'\g<2>', html)

open(HUB, 'w', encoding='utf-8').write(html)
print('groups:', len(groups), 'total links:', total, 'added origins:', sum(1 for o in add if o not in groups))
