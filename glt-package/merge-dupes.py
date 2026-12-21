#!/usr/bin/env python3
"""Merge adjacent case-duplicate 'From X' groups in the rushxo city-to-city hub."""
import re, shutil

HUB = '/var/www/rushxo.co.uk/city-to-city-transfers.html'
s = open(HUB, encoding='utf-8', errors='ignore').read()
shutil.copy(HUB, HUB + '.bak-merge')

BLK = re.compile(r'<h3 class="grp">From (.+?) <span class="cnt">\((\d+)\)</span></h3>((?:<img[^>]*>)?)<ul class="rl">(.*?)</ul>', re.S)

out = []
last_end = 0
pending = None  # (name, img, body, start)
merged = 0
chunks = []
pos = 0
res = []
prev = None
for m in BLK.finditer(s):
    name, _, img, body = m.group(1), m.group(2), m.group(3), m.group(4)
    if prev and prev['name'].lower() == name.lower() and s[prev['end']:m.start()].strip() == '':
        # merge into prev
        have = set(re.findall(r'href="([^"]+)"', prev['body']))
        for li in re.findall(r'<li>.*?</li>', body, re.S):
            href = re.search(r'href="([^"]+)"', li)
            if not href or href.group(1) not in have:
                prev['body'] += li
        prev['img'] = prev['img'] or img
        prev['end'] = m.end()
        merged += 1
        continue
    if prev:
        res.append(prev)
    prev = {'name': name, 'img': img, 'body': body, 'start': m.start(), 'end': m.end()}
if prev:
    res.append(prev)

# rebuild from the end to keep offsets valid
res_sorted = sorted(res, key=lambda b: b['start'], reverse=True)
for b in res_sorted:
    n = b['body'].count('<li')
    blk = (f'<h3 class="grp">From {b["name"]} <span class="cnt">({n})</span></h3>'
           + b['img'] + f'<ul class="rl">{b["body"]}</ul>')
    s = s[:b['start']] + blk + s[b['end']:]

open(HUB, 'w', encoding='utf-8').write(s)
print('merged duplicate groups:', merged)
