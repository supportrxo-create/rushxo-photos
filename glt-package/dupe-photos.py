#!/usr/bin/env python3
"""Find (and with --fix, remove) back-to-back content photos on rushxo pages.
Keeps the first image; drops the later adjacent one (ours: rx-photo first)."""
import glob, re, sys, collections

ROOT = '/var/www/rushxo.co.uk'
FIX = '--fix' in sys.argv
IMG = r'<img\b[^>]*>'
# two images separated only by whitespace / closing+opening wrapper tags (no text)
PAIR = re.compile(r'(' + IMG + r')((?:\s|</?(?:div|figure|picture|p|span)[^>]*>){0,6})(' + IMG + r')', re.S)

def is_content(tag):
    return not re.search(r'logo|icon|svg|heroimg|c\.gif|width="1"|tp-|badge', tag, re.I)

c = collections.Counter(); ex = {}; fixed = 0
for f in glob.glob(ROOT + '/**/*.html', recursive=True):
    s = open(f, encoding='utf-8', errors='ignore').read()
    # ignore the hero background block entirely
    body = re.sub(r'<div class="heroimg">.*?</div>', '', s, flags=re.S)
    hits = [m for m in PAIR.finditer(body) if is_content(m.group(1)) and is_content(m.group(3))
            and '<img' not in m.group(2)]
    if not hits:
        continue
    m = hits[0]
    k = (re.search(r'class="([^"]*)"', m.group(1)) or [None, 'none'])[1] + ' + ' + \
        (re.search(r'class="([^"]*)"', m.group(3)) or [None, 'none'])[1]
    c[k] += 1; ex.setdefault(k, f.replace(ROOT, ''))
    if FIX:
        t = s
        for m in hits:
            a, b = m.group(1), m.group(3)
            # drop the injected rx-photo if one of the pair is ours, else drop the second
            drop = a if 'rx-photo' in a and 'rx-photo' not in b else b
            t = t.replace(drop, '', 1)
        if t != s:
            open(f, 'w', encoding='utf-8').write(t); fixed += 1
for k, v in c.most_common(10):
    print(v, k, '|', ex[k])
print('pages with back-to-back photos:', sum(c.values()), '| fixed:', fixed)
