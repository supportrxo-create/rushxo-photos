#!/usr/bin/env python3
"""Extend LTT rewrites to the 'local picture' template: replace the body under
<h3>About {Place}</h3> with the pack's '{Place}||A little about' rewrite.
Same fact-token veto as lttrw.py. Undo log: /root/px/lttrw2-1229.jsonl"""
import json, re, os, glob, sys

ROOT = '/docker/lutontaxitransfers/html'
PACKDIR = '/root/px/lttrw'
UNDO = '/root/px/lttrw2-1229.jsonl'
APPLY = '--apply' in sys.argv

pack = {}
for f in sorted(glob.glob(PACKDIR + '/batch*.json')):
    for k, v in json.load(open(f)).items():
        pack['||'.join(p.strip() for p in k.split('||'))] = v

about = {k.split('||')[0]: v for k, v in pack.items() if k.split('||')[1] == 'A little about'}
print('about rewrites:', len(about))

def esc(t):
    t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return t.replace('&amp;amp;', '&amp;').replace('&amp;lt;', '&lt;').replace('&amp;gt;', '&gt;')

tokre = re.compile(r'\b(?:[ABM]\d+\w*|\d+)\b')
pages = rep = veto = 0
undo = open(UNDO, 'w') if APPLY else None
for d in sorted(os.listdir(ROOT)):
    fp = os.path.join(ROOT, d, 'index.html')
    if not os.path.isfile(fp):
        continue
    s = open(fp, encoding='utf-8').read()
    orig = s
    changed = False
    for place, rw in about.items():
        pat = re.compile(r'(<h3>About ' + re.escape(place) + r'</h3>)(.*?)(?=<h3|<h2|<footer[\s>]|</main)', re.S)
        m = pat.search(s)
        if not m:
            continue
        old_body = m.group(2)
        newtoks = set(tokre.findall(rw))
        oldtoks = set(tokre.findall(old_body)) | set(tokre.findall(place))
        if not newtoks <= oldtoks:
            veto += 1
            continue
        new = m.group(1) + '<p>' + esc(rw) + '</p>'
        s = s[:m.start()] + new + s[m.end():]
        rep += 1
        changed = True
    if changed:
        pages += 1
        if APPLY:
            undo.write(json.dumps({'f': fp, 'orig': orig}) + '\n')
            open(fp, 'w', encoding='utf-8').write(s)
print(('APPLIED' if APPLY else 'DRY') + ': %d pages, %d about-blocks replaced, %d vetoed' % (pages, rep, veto))
