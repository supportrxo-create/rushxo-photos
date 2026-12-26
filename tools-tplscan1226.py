#!/usr/bin/env python3
# tplscan1226: template-fault scan on route pages of every transfer site; --apply fixes the safe ones:
#  empty sections (heading + nothing), duplicate H2 sections (second copy), 2+ copyright lines (keep first).
#  Title/H1 price vs the page's own lowest fare-table price is REPORTED only.
import os, re, sys, tarfile, collections
APPLY = '--apply' in sys.argv
SITES = {'lt247': '/docker/lutontaxi247/html', 'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site',
         'hlt': '/docker/heathrowlicensedtaxis/html', 'ath': '/docker/airporttaxihire/site', 'banb': '/docker/banburytaxis/site',
         'don': '/docker/taxidoncaster/site', 'wfc': '/var/www/woodfordchauffeurcars.co.uk'}
EMPTY = re.compile(r'<section\b[^>]*>\s*(?:<div[^>]*>\s*)?<h2[^>]*>[^<]{2,90}</h2>\s*(?:<div[^>]*>\s*</div>\s*)?(?:</div>\s*)?</section>\s*')
COPY = re.compile(r'(<(p|span|div)\b[^>]*>[^<]{0,40}(?:&copy;|©)[^<]{0,200}</\2>)')
os.makedirs('/root/px/tplscan1226', exist_ok=True)
for k, root in SITES.items():
    st = collections.Counter(); ch = []; mism = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', '_retired', 'assets', 'img', 'images', 'css', 'js', 'amp'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, root)
            if '-to-' not in rel: continue
            h = open(p, encoding='utf-8', errors='ignore').read(); h2 = h
            h3 = EMPTY.sub('', h2)
            if h3 != h2: st['empty-section'] += 1; h2 = h3
            cs = COPY.findall(h2)
            if len(cs) > 1:
                for c, _ in cs[1:]: h2 = h2.replace(c, '', 1)
                st['extra-copyright'] += 1
            heads = re.findall(r'<h2[^>]*>(.*?)</h2>', h2, re.S)
            dupe = [x for x, n in collections.Counter(re.sub(r'<[^>]+>', '', x).strip() for x in heads).items() if n > 1 and x]
            if dupe: st['dup-h2-pages'] += 1
            t = re.search(r'<title>[^<]*?from (?:£|&pound;)(\d+)', h2)
            fares = [int(x) for x in re.findall(r'from\s*(?:£|&pound;)\s?(\d+)</(?:b|td|strong)>', h2)]
            if t and fares and int(t.group(1)) != min(fares): mism.append((rel, t.group(1), min(fares)))
            if h2 != h: ch.append((p, h2))
    print(k, dict(st), 'title-vs-table price mismatches', len(mism), mism[:3])
    if APPLY and ch:
        with tarfile.open(f'/root/px/tplscan1226/{k}.tgz', 'w:gz') as t:
            for p, _ in ch: t.add(p)
        for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
print('APPLIED' if APPLY else 'DRY')
