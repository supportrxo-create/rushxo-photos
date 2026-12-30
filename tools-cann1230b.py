#!/usr/bin/env python3
"""Cannibalisation fixes round 2 (30 Dec exports: HLT, GAT, Banbury, ATH).
1. HLT: blog/heathrow-terminals-explained duplicates blog/which-heathrow-terminal
   (121-imp winner) -> canonical + de-optimised title.
2. GAT: cities/cambridge hub splits with gatwick-to-cambridge route -> exact-match
   title on the route page + exact-anchor link from the hub.
3. Ordered-token twin scan (same-direction taxi/transfer/chauffeur/cars variants)
   on HLT, GAT, Banbury, LT247, ATH and GLT: self-canonical losers are
   canonicalised to the better-linked winner. Reverse routes are NOT grouped.
Undo: /root/px/cann1230b.jsonl"""
import os, re, json, sys
from collections import defaultdict

APPLY = '--apply' in sys.argv
undo = open('/root/px/cann1230b.jsonl', 'a') if APPLY else None
changed = []

def load(p): return open(p, encoding='utf-8').read()

def save(p, s, note):
    changed.append((p, note))
    if APPLY:
        undo.write(json.dumps({'path': p, 'note': note}) + '\n')
        open(p, 'w', encoding='utf-8').write(s)

def set_title(s, new):
    s = re.sub(r'<title>.*?</title>', '<title>' + new + '</title>', s, 1, re.S)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
               r'\g<1>' + new.replace('&amp;', '&').replace('&#8212;', '-') + r'\g<2>', s, 1)
    return s

def set_canonical(s, url):
    s2 = re.sub(r'(rel="canonical" href=")[^"]*(")', r'\g<1>' + url + r'\g<2>', s, 1)
    if s2 == s:
        s2 = re.sub(r'(href=")[^"]*(" rel="canonical")', r'\g<1>' + url + r'\g<2>', s, 1)
    return s2

def insert_after_h1(s, html):
    i = s.find('</h1>')
    if i < 0: return s
    j = i + len('</h1>')
    return s[:j] + html + s[j:]

# ---------- HLT: which-terminal blog pair ----------
H = '/docker/heathrowlicensedtaxis/html'
p = H + '/blog/heathrow-terminals-explained/index.html'
if os.path.isfile(p):
    s = load(p)
    s = set_canonical(s, 'https://heathrowlicensedtaxis.co.uk/blog/which-heathrow-terminal/')
    s = set_title(s, 'Heathrow Terminal Layouts: Walk-Through Notes | Heathrow Licensed Taxis')
    if 'cx1230' not in s:
        s = insert_after_h1(s, '<p class="cx1230"><a href="/blog/which-heathrow-terminal/"><strong>Looking up which terminal your airline uses? Start here &rarr;</strong></a></p>')
    save(p, s, 'HLT terminals-explained consolidate')

# ---------- GAT: cambridge hub vs route ----------
GA = '/docker/gatwick-airporttaxis/site'
p = GA + '/gatwick-to-cambridge/index.html'
if os.path.isfile(p):
    s = load(p)
    s = set_title(s, 'Taxi Gatwick to Cambridge &#8212; Fixed Price, Door-to-Door | Gatwick Airport Taxis')
    save(p, s, 'GAT gatwick-to-cambridge exact-match title')
p = GA + '/cities/cambridge/index.html'
if os.path.isfile(p):
    s = load(p)
    if 'cx1230' not in s:
        s = insert_after_h1(s, '<p class="cx1230"><a href="/gatwick-to-cambridge/"><strong>Taxi Gatwick to Cambridge &mdash; fixed price, door-to-door &rarr;</strong></a></p>')
        save(p, s, 'GAT cities/cambridge link to route')

# ---------- twin scan ----------
SITES = [
    ('/docker/heathrowlicensedtaxis/html', 'https://heathrowlicensedtaxis.co.uk'),
    ('/docker/gatwick-airporttaxis/site', 'https://gatwick-airporttaxis.com'),
    ('/docker/banburytaxis/site', 'https://banburytaxis.com'),
    ('/docker/lutontaxi247/html', 'https://lutontaxi247.com'),
    ('/docker/getlondontransfer/html', 'https://getlondontransfer.co.uk'),
]
for cand_ath in ('/docker/airporttaxihire/html', '/docker/airporttaxihire/site',
                 '/var/www/airporttaxihire.com'):
    if os.path.isdir(cand_ath):
        SITES.append((cand_ath, 'https://airporttaxihire.com'))
        break

STOP = {'taxi', 'taxis', 'transfer', 'transfers', 'chauffeur', 'chauffeurs', 'private', 'cars'}
SKIPD = {'assets', 'img', 'css', 'js', 'booking', 'booking-logs', '_retired_pages',
         'getlondontransfer-booking', 'es', 'he', 'ar', 'ur', 'hi', 'ja', 'zh', 'live',
         'corporate-admin', 'documents'}

for root, base in SITES:
    groups = defaultdict(list)
    for dp, ds, fs in os.walk(root):
        ds[:] = [d for d in ds if d not in SKIPD]
        for f in fs:
            if not f.endswith('.html'): continue
            rel = os.path.join(dp, f).replace(root, '')
            slug = rel[:-5].replace('/index', '')
            toks = tuple(t for t in re.split(r'[-/]', slug.strip('/')) if t and t not in STOP)
            if toks: groups[toks].append(rel)
    dups = {k: v for k, v in groups.items() if len(v) > 1}
    if not dups:
        print(base, ': no twin groups')
        continue
    cand = {rel for v in dups.values() for rel in v}
    href = {rel: rel.replace('/index.html', '/') for rel in cand}
    counts = dict.fromkeys(cand, 0)
    for dp, ds, fs in os.walk(root):
        ds[:] = [d for d in ds if d not in SKIPD]
        for f in fs:
            if not f.endswith('.html'): continue
            try: t = open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read()
            except Exception: continue
            for rel in cand:
                if 'href="' + href[rel] + '"' in t:
                    counts[rel] += 1
    print('=====', base, '| twin groups:', len(dups))
    for k, v in sorted(dups.items()):
        v2 = sorted(v, key=lambda r: -counts[r])
        winner, losers = v2[0], v2[1:]
        wurl = base + href[winner]
        print('GROUP', ' | '.join(f'{r}({counts[r]})' for r in v2))
        for lo in losers:
            s = load(root + lo)
            m = re.search(r'rel="canonical" href="([^"]*)"|href="([^"]*)" rel="canonical"', s)
            cur = (m.group(1) or m.group(2)) if m else ''
            if not cur:
                print('  no canonical tag:', lo)
            elif href[lo] in cur:
                s2 = set_canonical(s, wurl)
                if s2 != s:
                    save(root + lo, s2, f'{base} canonical {lo} -> {href[winner]}')
            elif href[winner] in cur:
                pass
            else:
                print('  canonical elsewhere:', lo, '->', cur)

print(('APPLIED' if APPLY else 'DRY RUN') + f' | files changed: {len(changed)}')
for p, n in changed:
    print(' *', n)
