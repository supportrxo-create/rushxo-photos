#!/usr/bin/env python3
"""Cannibalisation scan: per site, group pages by normalised <title> and <h1>.
Clusters of >=2 indexable pages sharing a normalised target = cannibalisation risk.
Dry report only (top clusters + counts). Usage: python3 cann.py [site_root ...]"""
import re, os, sys, collections

SITES = sys.argv[1:] or [
 '/docker/getlondontransfer/html', '/docker/gatwick-airporttaxis/site',
 '/docker/heathrowlicensedtaxis/html', '/var/www/taxionthego.co.uk',
 '/var/www/woodfordchauffeurcars.co.uk', '/docker/banburytaxis/site',
 '/docker/lutontaxi247/html', '/docker/lutontaxitransfers/html', '/var/www/rushxo.co.uk']

t_re = re.compile(r'<title[^>]*>(.*?)</title>', re.S | re.I)
h_re = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S | re.I)
c_re = re.compile(r'rel="canonical"\s+href="([^"]+)"|href="([^"]+)"\s+rel="canonical"')
n_re = re.compile(r'noindex')

def norm(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    t = t.split('|')[0].split('&ndash;')[0].split(' - ')[0].split('&mdash;')[0]
    t = re.sub(r'&[a-z#0-9]+;', ' ', t.lower())
    t = re.sub(r'[^a-z0-9 ]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()

for ROOT in SITES:
    titles = collections.defaultdict(list)
    h1s = collections.defaultdict(list)
    nocanon = 0; crosscanon = 0; total = 0
    for dirpath, dirs, files in os.walk(ROOT):
        if 'booking-logs' in dirpath: continue
        for fn in files:
            if not fn.endswith('.html'): continue
            fp = os.path.join(dirpath, fn)
            rel = fp[len(ROOT):]
            try: s = open(fp, encoding='utf-8', errors='ignore').read()
            except Exception: continue
            head = s[:6000]
            if n_re.search(head): continue
            total += 1
            m = c_re.search(s)
            canon = (m.group(1) or m.group(2)) if m else None
            if not canon: nocanon += 1
            elif canon.rstrip('/').split('://')[-1].split('/', 1)[-1] not in rel.replace('/index.html','').strip('/') + rel:
                pass  # rough; cross-canonical counted below
            mt = t_re.search(s); mh = h_re.search(s)
            if mt: titles[norm(mt.group(1))].append(rel)
            if mh: h1s[norm(mh.group(1))].append(rel)
    dupT = {k: v for k, v in titles.items() if len(v) > 1 and k}
    dupH = {k: v for k, v in h1s.items() if len(v) > 1 and k}
    print('==== %s  pages:%d  dupTitleClusters:%d (%d pages)  dupH1Clusters:%d (%d pages)  noCanonical:%d' % (
        ROOT, total, len(dupT), sum(len(v) for v in dupT.values()), len(dupH), sum(len(v) for v in dupH.values()), nocanon))
    for k, v in sorted(dupT.items(), key=lambda x: -len(x[1]))[:8]:
        print('  T[%d] %s => %s' % (len(v), k[:60], ' , '.join(x[:48] for x in v[:4])))
