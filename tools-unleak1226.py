#!/usr/bin/env python3
"""Remove the exemplar's enrich block that leaked into reskinned route/hub pages
via the copied tail shell: 'Your Poplar to Heathrow journey' on GLT,
'Your Bromley to Gatwick journey' on GAT. Only touches files with rx1226 and
only the enrich1225 block whose h2 names the exemplar route. Backups to
/root/px/unleak1226/<site>/. Dry run by default; --apply writes."""
import os, re, sys, shutil
APPLY = '--apply' in sys.argv
SITES = {'glt': ('/docker/getlondontransfer/html', 'Poplar'),
         'gat': ('/docker/gatwick-airporttaxis/site', 'Bromley')}
BAK = '/root/px/unleak1226'
for k, (root, word) in SITES.items():
    pat = re.compile(r'\s*<!--enrich1225-->\s*<section[^>]*>\s*<h2[^>]*>Your ' + word + r' to [^<]*</h2>.*?</section>\s*', re.S)
    fixed = multi = 0
    for dp, ds, fs in os.walk(root):
        for fn in fs:
            if not fn.endswith('.html'): continue
            p = os.path.join(dp, fn)
            try: h = open(p, encoding='utf-8', errors='ignore').read()
            except Exception: continue
            if 'rx1226' not in h or ('Your %s to' % word) not in h: continue
            # never strip the exemplar page's own block
            if ('/' + word.lower() + '-to-') in p: continue
            h2, n = pat.subn('\n', h)
            if n == 0: continue
            if n > 1: multi += 1
            if APPLY:
                bd = os.path.join(BAK, k); os.makedirs(bd, exist_ok=True)
                bp = os.path.join(bd, os.path.relpath(p, root).replace('/', '_'))
                if not os.path.exists(bp): shutil.copy2(p, bp)
                open(p, 'w', encoding='utf-8').write(h2)
            fixed += 1
    print('%s: fixed=%d multi_block=%d' % (k, fixed, multi))
print('UNLEAK1226', 'APPLIED' if APPLY else 'DRY')
