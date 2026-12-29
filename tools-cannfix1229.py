#!/usr/bin/env python3
"""Cannibalisation fixer. For each duplicate-normalised-<title> cluster on a site:
 - if cluster pages' normalised H1s are UNIQUE -> rewrite each non-first page's <title>
   to its own H1 text + existing brand tail (differentiation).
 - if H1s collide too -> true duplicates: winner = most visible words; losers get
   rel=canonical swapped to winner URL and are removed from sitemap.xml.
Undo: /root/px/cannfix1229-<root>.jsonl   Usage: cannfix.py SITE_ROOT BASE_URL [--apply]"""
import re, os, sys, json, collections

ROOT = sys.argv[1]; BASE = sys.argv[2].rstrip('/')
APPLY = '--apply' in sys.argv
UNDO = '/root/px/cannfix1229-' + ROOT.strip('/').replace('/', '_') + '.jsonl'

t_re = re.compile(r'(<title[^>]*>)(.*?)(</title>)', re.S | re.I)
h_re = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S | re.I)
c_re = re.compile(r'(<link\s+rel="canonical"\s+href=")([^"]+)(")')
c_re2 = re.compile(r'(<link\s+href=")([^"]+)("\s+rel="canonical")')

def norm(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    t = t.split('|')[0].split('&ndash;')[0].split(' - ')[0].split('&mdash;')[0]
    t = re.sub(r'&[a-z#0-9]+;', ' ', t.lower())
    t = re.sub(r'[^a-z0-9 ]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()

def words(s):
    b = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    return len(re.sub(r'<[^>]+>', ' ', b).split())

def url_of(rel):
    p = rel.replace('/index.html', '/').replace('//', '/')
    return BASE + p

pages = {}
for dirpath, dirs, files in os.walk(ROOT):
    if 'booking-logs' in dirpath: continue
    for fn in files:
        if not fn.endswith('.html'): continue
        fp = os.path.join(dirpath, fn)
        if re.match(r'^/[a-z]{2}(/|$)', fp[len(ROOT):]): continue  # leave language variants alone
        s = open(fp, encoding='utf-8', errors='ignore').read()
        if 'noindex' in s[:6000]: continue
        mt = t_re.search(s)
        if not mt: continue
        pages[fp] = (norm(mt.group(2)), s)

clusters = collections.defaultdict(list)
for fp, (nt, s) in pages.items():
    if nt: clusters[nt].append(fp)
clusters = {k: v for k, v in clusters.items() if len(v) > 1}
print('clusters:', len(clusters))

smap_path = os.path.join(ROOT, 'sitemap.xml')
smap = open(smap_path, encoding='utf-8').read() if os.path.exists(smap_path) else None
retitled = canoned = 0
undo = open(UNDO, 'w') if APPLY else None

def save(fp, orig, new):
    if APPLY:
        undo.write(json.dumps({'f': fp, 'orig': orig}) + '\n')
        open(fp, 'w', encoding='utf-8').write(new)

for nt, fps in sorted(clusters.items()):
    h1s = {}
    for fp in fps:
        m = h_re.search(pages[fp][1])
        h1s[fp] = norm(m.group(1)) if m else ''
    if len(set(h1s.values())) == len(fps):
        # differentiate: retitle all but the first (keep shortest path as-is)
        keep = min(fps, key=lambda f: len(f))
        for fp in fps:
            if fp == keep: continue
            s = pages[fp][1]
            m = h_re.search(s); mt = t_re.search(s)
            h1txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', m.group(1))).strip()
            tail = mt.group(2).split('|')[-1].strip() if '|' in mt.group(2) else ''
            newtitle = h1txt + ((' | ' + tail) if tail and norm(tail) != norm(h1txt) else '')
            if norm(newtitle) == nt:  # H1 same as title text; add path hint
                slugbits = os.path.dirname(fp if fp.endswith('index.html') else fp)[len(ROOT):].strip('/').replace('-', ' ').title() or os.path.basename(fp)[:-5].replace('-', ' ').title()
                newtitle = h1txt + ' (' + slugbits[:40] + ')' + ((' | ' + tail) if tail else '')
            new = s[:mt.start()] + mt.group(1) + newtitle + mt.group(3) + s[mt.end():]
            save(fp, s, new); retitled += 1
            print('RETITLE %s -> %s' % (fp[len(ROOT):], newtitle[:70]))
    else:
        winner = max(fps, key=lambda f: words(pages[f][1]))
        wurl = url_of(winner[len(ROOT):])
        for fp in fps:
            if fp == winner: continue
            s = pages[fp][1]
            m = c_re.search(s) or c_re2.search(s)
            if m:
                new = s[:m.start()] + m.group(1) + wurl + m.group(3) + s[m.end():]
            else:
                new = s.replace('</head>', '<link rel="canonical" href="' + wurl + '">\n</head>', 1)
            save(fp, s, new); canoned += 1
            lurl = url_of(fp[len(ROOT):])
            if smap and APPLY:
                smap = re.sub(r'<url>\s*<loc>' + re.escape(lurl) + r'</loc>.*?</url>\s*', '', smap, flags=re.S)
            print('CANON %s -> %s' % (fp[len(ROOT):], wurl))
if smap and APPLY:
    open(smap_path, 'w', encoding='utf-8').write(smap)
print(('APPLIED' if APPLY else 'DRY') + ': %d retitled, %d canonicalised' % (retitled, canoned))
