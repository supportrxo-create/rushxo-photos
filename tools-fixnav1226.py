#!/usr/bin/env python3
"""Repair the nav-label corruption from the stale patch1226 run.

Old script replaced, in the shell region of every reskinned page:
  lt247/ltt: first '>Contact<'   -> '>{Route Label}<'   (main nav corrupted)
  gat:       first '>Book Now<'  -> '>{Route Label}<'   (CTA corrupted)
  glt:       '>/ Poplar to Heathrow<' -> '>{Label}<'    (lost '/ ' separator)
This pass finds '>{Label}<' in the pre-marker shell region and restores:
  lt247/ltt -> '>Contact<' ; gat -> '>Book Now<' ; glt -> '>/ {Label}<'
hlt needed no repair (its replacement was the intended one).
--apply writes; default dry.
"""
import sys, os, re, glob, html as H

APPLY = '--apply' in sys.argv
RSK = '<!--reskin1225-->'

def pretty(slug):
    return slug.replace('-', ' ').title().replace(' And ', ' and ').replace(' Upon ', ' upon ')

JOBS = [
 ('glt', '/docker/getlondontransfer/html', True, 'sep'),
 ('lt247', '/docker/lutontaxi247/html', False, 'Contact'),
 ('ltt', '/docker/lutontaxitransfers/html', False, 'Contact'),
 ('gat', '/docker/gatwick-airporttaxis/site', False, 'Book Now'),
]

for site, root, flat, restore in JOBS:
    files = glob.glob(root + ('/*-to-*.html' if flat else '/*-to-*/index.html'))
    fixed = 0; miss = 0
    for f in files:
        txt = open(f, encoding='utf-8', errors='replace').read()
        if RSK not in txt: continue
        sl = os.path.basename(f)[:-5] if flat else os.path.basename(os.path.dirname(f))
        m = re.match(r'(.+?)-to-(.+?)(?:-taxi|-transfer)?$', sl)
        if not m: continue
        label = H.escape('%s to %s' % (pretty(m.group(1)), pretty(m.group(2))))
        shell, rest = txt.split(RSK, 1)
        if restore == 'sep':
            pat = re.compile(r'>(\s*)' + re.escape(label) + r'(\s*)<')
            if not pat.search(shell):
                miss += 1; continue
            shell = pat.sub(lambda mm: '>%s/ %s%s<' % (mm.group(1), label, mm.group(2)), shell, count=1)
        else:
            tgt = '>%s<' % label
            if tgt not in shell:
                miss += 1; continue
            shell = shell.replace(tgt, '>%s<' % restore, 1)
        if APPLY:
            open(f, 'w', encoding='utf-8').write(shell + RSK + rest)
        fixed += 1
    print('%s: repaired=%d no_target=%d of %d' % (site, fixed, miss, len(files)))
print('FIXNAV1226', 'APPLIED' if APPLY else 'DRY')
