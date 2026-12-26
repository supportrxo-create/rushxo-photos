#!/usr/bin/env python3
# enrfix1226: inside the <!--enrich1225--> block remove guessed motorway claims; on lt247 drop the
# duplicate "Choose your vehicle" list that contradicts the page's own fare table. --apply writes.
import os, re, sys, tarfile
APPLY = '--apply' in sys.argv
SITES = {'lt247': '/docker/lutontaxi247/html', 'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site',
         'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html'}
SENT = re.compile(r'\s*The journey is a straightforward [^.<]*\.')
CORR = re.compile(r'(Drop-off tip:\s*)The [AM]\d+[^;<]*is the main corridor;\s*([a-z])')
VEH = re.compile(r'<h2[^>]*>Choose your vehicle</h2>.*?(?=<h2)', re.S)
os.makedirs('/root/px/enrfix1226', exist_ok=True)
for k, root in SITES.items():
    ch = []; n = {'sent': 0, 'corr': 0, 'veh': 0}
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', '_retired'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f)
            h = open(p, encoding='utf-8', errors='ignore').read()
            i = h.find('<!--enrich1225-->')
            if i < 0: continue
            j = h.find('</section>', i)
            if j < 0: continue
            blk = h[i:j]
            b2, a = SENT.subn('', blk); n['sent'] += a
            b2, a = CORR.subn(lambda m: m.group(1) + m.group(2).upper(), b2); n['corr'] += a
            if k == 'lt247' and '<table class="ptab"' in h[:i]:
                b2, a = VEH.subn('', b2); n['veh'] += a
            if b2 != blk: ch.append((p, h[:i] + b2 + h[j:]))
    print(k, 'changed', len(ch), n)
    if APPLY and ch:
        with tarfile.open(f'/root/px/enrfix1226/{k}.tgz', 'w:gz') as t:
            for p, _ in ch: t.add(p)
        for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
print('APPLIED' if APPLY else 'DRY')
