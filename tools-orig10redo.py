# restore orig10 backups for pages touching given place slugs, so orig10 can rebuild them with better profiles
import os, re, sys, shutil
slugs = sys.argv[1].split(',')
rx = re.compile(r'(^|[-/])(%s)([-/.]|$)' % '|'.join(map(re.escape, slugs)))
SITES = {'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site'}
for s, root in SITES.items():
    bak = '/root/px/orig10/' + s; n = 0
    for dp, dn, fn in os.walk(bak):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), bak)
            if not rx.search(rel): continue
            live = os.path.join(root, rel)
            if os.path.exists(live) and '<!--orig10-->' in open(live, encoding='utf-8', errors='replace').read():
                shutil.copy2(os.path.join(dp, f), live); n += 1
    print('redo', s, n)
