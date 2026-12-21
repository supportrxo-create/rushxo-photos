#!/usr/bin/env python3
import re, json, glob, os
ROOTS = ['/var/www/rushxo.co.uk', '/var/www/taxionthego.co.uk', '/docker/taxionthego/html',
         '/docker/getlondontransfer/html', '/docker/intl/html', '/var/www/woodfordchauffeurcars.co.uk']
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
for r in ROOTS:
    for f in glob.glob(r + '/**/*.html', recursive=True):
        s = open(f, encoding='utf-8', errors='ignore').read()
        for b in LD.findall(s):
            try: json.loads(b)
            except Exception as e:
                m = re.search(r'char (\d+)', str(e)); p = int(m.group(1)) if m else 0
                print('BADJSON', f, '|', str(e)[:60], '|', repr(b[max(0, p-70):p+40]))
D = '/docker/getlondontransfer/html'
thin = [f for f in glob.glob(D + '/*-to-*-taxi.html') if os.path.getsize(f) < 8192]
print('THIN', len(thin), ' '.join(os.path.basename(f) for f in thin))
E = '/docker/getlondontransfer/enrichment-data'
have = set()
for j in glob.glob(E + '/*.json'):
    try:
        for e in json.load(open(j)):
            have.add(e.get('slug', ''))
    except Exception: pass
print('in enrichment data:', [os.path.basename(f)[:-5] in have for f in thin])
