#!/usr/bin/env python3
# iata1226: disambiguate route pages by airport. In <title>, og:title and the first <h1>, add the IATA code after
# the first airport name ("Luton Airport" -> "Luton Airport (LTN)"). Only when the code is not already there.
import os, re, sys, tarfile
APPLY = '--apply' in sys.argv
SITES = {'lt247': '/docker/lutontaxi247/html', 'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site',
         'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'ath': '/docker/airporttaxihire/site',
         'banb': '/docker/banburytaxis/site', 'don': '/docker/taxidoncaster/site', 'wfc': '/var/www/woodfordchauffeurcars.co.uk'}
AP = [('London City Airport', 'LCY'), ('Luton Airport', 'LTN'), ('Heathrow Airport', 'LHR'), ('Gatwick Airport', 'LGW'),
      ('Stansted Airport', 'STN'), ('Southend Airport', 'SEN')]
PAT = re.compile(r'(?<![A-Za-z])(' + '|'.join(re.escape(a) for a, _ in AP) + r')(?!\s*\()')
CODE = dict(AP)
def fix(s):
    if any(f'({c})' in s for _, c in AP): return s
    return PAT.sub(lambda m: f'{m.group(1)} ({CODE[m.group(1)]})', s, 1)
os.makedirs('/root/px/iata1226', exist_ok=True)
for k, root in SITES.items():
    ch = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', '_retired', 'assets', 'img', 'css', 'js', 'amp'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, root)
            if '-to-' not in rel: continue
            h = open(p, encoding='utf-8', errors='ignore').read()
            m = re.search(r'<title>(.*?)</title>', h, re.S)
            if not m: continue
            t2 = fix(m.group(1))
            if t2 == m.group(1): continue
            if len(re.sub(r'&[a-z]+;', 'x', t2)) > 75: continue  # keep titles within display length
            h2 = h.replace(m.group(0), f'<title>{t2}</title>', 1)
            h2 = re.sub(r'(<meta property="og:title" content=")([^"]*)', lambda x: x.group(1) + fix(x.group(2)), h2, 1)
            h2 = re.sub(r'(<h1[^>]*>)(.*?)(</h1>)', lambda x: x.group(1) + fix(x.group(2)) + x.group(3), h2, 1, re.S)
            ch.append((p, h2))
    print(k, 'pages', len(ch))
    if APPLY and ch:
        with tarfile.open(f'/root/px/iata1226/{k}.tgz', 'w:gz') as t:
            for p, _ in ch: t.add(p)
        for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
print('APPLIED' if APPLY else 'DRY')
