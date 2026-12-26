#!/usr/bin/env python3
# rxsm1226: drop every sitemap URL that redirects (checked against the origin container) from rushxo.co.uk sitemaps.
import re, sys, glob, subprocess, tarfile, concurrent.futures as cf
R = '/var/www/rushxo.co.uk'; APPLY = '--apply' in sys.argv
ip = subprocess.run("docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}' rushxo-uk-web", shell=True, capture_output=True, text=True).stdout.split()[0]
sms = [p for p in glob.glob(R + '/sitemap*.xml') if '.bak' not in p]
urls = set()
for p in sms: urls |= set(re.findall(r'<loc>https://rushxo\.co\.uk(/[^<]*)</loc>', open(p, encoding='utf-8').read()))
def code(u):
    r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', '-H', 'Host: rushxo.co.uk', '-H', 'X-Forwarded-Proto: https', f'http://{ip}{u}'], capture_output=True, text=True)
    return u, r.stdout
with cf.ThreadPoolExecutor(24) as ex: res = dict(ex.map(code, sorted(urls)))
bad = {u for u, c in res.items() if c != '200'}
from collections import Counter
print('sitemaps', [p.split('/')[-1] for p in sms], 'urls', len(urls), 'status', Counter(res.values()))
ch = []
for p in sms:
    x = open(p, encoding='utf-8').read()
    x2 = re.sub(r'\s*<url>\s*<loc>https://rushxo\.co\.uk(/[^<]*)</loc>.*?</url>', lambda m: '' if m.group(1) in bad else m.group(0), x, flags=re.S)
    n = x.count('<url>') - x2.count('<url>')
    print(p.split('/')[-1], 'remove', n, 'keep', x2.count('<url>'))
    if n: ch.append((p, x2))
if APPLY:
    with tarfile.open('/root/px/rxsm1226.tgz', 'w:gz') as t:
        for p, _ in ch: t.add(p)
    for p, x2 in ch: open(p, 'w', encoding='utf-8').write(x2)
    print('APPLIED')
