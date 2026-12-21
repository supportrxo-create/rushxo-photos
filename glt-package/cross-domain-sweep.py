#!/usr/bin/env python3
"""Reports every reference between the network's own brand domains, across all site roots."""
import re, glob, os, collections

BRANDS = ['rushxo', 'getlondontransfer', 'taxionthego', 'banburytaxis', 'taxidoncaster',
          'airporttaxihire', 'taxirater', 'woodfordchauffeurcars', 'gatwickairporttaxis',
          'gatwick-airporttaxis']
rx = re.compile(r'https?://[a-z0-9.-]*(?:' + '|'.join(BRANDS) + r')[a-z0-9.-]*[^\s"\'<>]*', re.I)

roots = sorted(set(glob.glob('/var/www/*') + glob.glob('/docker/*/html')))
report = {}
for root in roots:
    if not os.path.isdir(root):
        continue
    own = next((b for b in BRANDS if b in root.replace('-', '')), None)
    own2 = next((b for b in BRANDS if b in root), own)
    hits = collections.Counter()
    nfiles = 0
    for f in glob.glob(root + '/**/*.*', recursive=True):
        if not f.endswith(('.html', '.htm', '.js', '.css', '.xml', '.php', '.json', '.txt')):
            continue
        try:
            s = open(f, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        for m in rx.findall(s):
            host = re.sub(r'^https?://', '', m).split('/')[0].lower()
            tok = next((b for b in BRANDS if b.replace('-', '') in host.replace('-', '')), host)
            if own2 and tok == own2:
                continue  # self-reference
            hits[(tok, os.path.relpath(f, root))] += 1
        nfiles += 1
    if hits:
        report[root] = hits
for root, hits in report.items():
    print('==', root)
    agg = collections.Counter()
    for (tok, f), c in hits.items():
        agg[tok] += c
    for tok, c in agg.most_common():
        print(f'   {tok}: {c} refs in {len([1 for (t, _f) in hits if t == tok])} files')
    for (tok, f), c in sorted(hits.items())[:8]:
        print(f'     e.g. {tok} <- {f} (x{c})')
print('--- done,', len(report), 'roots with cross-domain refs')
