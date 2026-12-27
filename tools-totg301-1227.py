#!/usr/bin/env python3
# totg301-1227: turn taxionthego.co.uk + .com into a like-for-like 301 to getlondontransfer.co.uk.
# Reads /root/px/totgmap.tsv, writes nginx map + redirect-only server, keeps backups, tests, reloads (only if test passes).
import os, subprocess, shutil, time, sys
D = '/docker/taxionthego'; NG = D + '/nginx'; TS = time.strftime('%Y%m%d-%H%M%S')
rows = [l.rstrip('\n').split('\t') for l in open('/root/px/totgmap.tsv') if l.strip()]
lines = []; seen = set()
for rel, tgt, how in rows:
    keys = ['/'] if rel == 'index' else ['/' + rel, '/' + rel + '.html', '/' + rel + '/', '/' + rel + '/index.html']
    for k in keys:
        if k in seen: continue
        seen.add(k); lines.append('"%s" "%s";' % (k, tgt))
lines.append('"/index.html" "";')
os.makedirs(NG + '/rxtg', exist_ok=True)
open(NG + '/rxtg/totg-to-glt.map', 'w').write('\n'.join(lines) + '\n')
conf = r'''# taxionthego.co.uk / .com -> getlondontransfer.co.uk, like-for-like 301 (27 Dec 2026). Old config: default.conf.pre301-%s
map_hash_bucket_size 256;
map_hash_max_size 16384;
map $uri $totg_glt { default "__none__"; include /etc/nginx/rxtg/totg-to-glt.map; }
server {
    listen 80 default_server;
    server_name taxionthego.com www.taxionthego.com taxionthego.co.uk www.taxionthego.co.uk;
    location ^~ /.well-known/ { root /usr/share/nginx/html; }
    location / {
        if ($totg_glt = "__none__") { return 301 https://getlondontransfer.co.uk/; }
        return 301 https://getlondontransfer.co.uk/$totg_glt;
    }
}
''' % TS
print('map entries', len(lines))
if '--apply' not in sys.argv: print(conf); sys.exit()
shutil.copy(NG + '/default.conf', NG + '/default.conf.pre301-' + TS)
shutil.copy(NG + '/default.conf', '/root/px/totg-default.conf.pre301-' + TS)
open(NG + '/default.conf', 'w').write(conf)
cn = subprocess.run("docker ps --format '{{.Names}}' | grep -i taxionthego | grep -v php | head -1", shell=True, capture_output=True, text=True).stdout.strip()
t = subprocess.run(['docker', 'exec', cn, 'nginx', '-t'], capture_output=True, text=True)
print(cn, t.returncode, t.stderr[-300:])
if t.returncode != 0:
    shutil.copy(NG + '/default.conf.pre301-' + TS, NG + '/default.conf'); print('RESTORED old config, nothing changed'); sys.exit(1)
r = subprocess.run(['docker', 'exec', cn, 'nginx', '-s', 'reload'], capture_output=True, text=True); print('reload', r.returncode, r.stderr[-200:])
