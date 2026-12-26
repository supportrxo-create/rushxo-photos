#!/usr/bin/env python3
# focus2-1226: route pages -> transfer-focused.
#  removes off-target encyclopedic sections (schools, shopping, hotels, popular places, events, hospitals lists)
#  trims "About X" sections to their first paragraph (drops history / neighbourhood essays)
#  LTT: empty "Cruise ports" footer heading -> link to /cruise-ports/ hub
import os, re, sys, tarfile
APPLY = '--apply' in sys.argv
SITES = {'ath': '/docker/airporttaxihire/site', 'banb': '/docker/banburytaxis/site', 'gat': '/docker/gatwick-airporttaxis/site',
         'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'totg': '/docker/taxionthego/html', 'wfc': '/var/www/woodfordchauffeurcars.co.uk', 'don': '/docker/taxidoncaster/site'}
OFF = r'(?:Schools and universities (?:in|near)|Shopping (?:in|near)|Hotels (?:in|near) [^<]{1,60} we serve|Hotels (?:in|near)|Hospitals and clinics (?:in|near)|Popular places (?:in|near)|Events and busy days (?:in|near))'
SEC = re.compile(r'<h2\b[^>]*>\s*' + OFF + r'[^<]*</h2>\s*(?:(?:<ul\b.*?</ul>|<ol\b.*?</ol>|<p\b.*?</p>)\s*)+', re.S)
ABOUT = re.compile(r'(<h2\b[^>]*>\s*About [^<]{1,60}</h2>\s*<p\b.*?</p>)((?:\s*<p\b.*?</p>)+)', re.S)
os.makedirs('/root/px/focus2', exist_ok=True)
for k, root in SITES.items():
    ch = []; st = {'sec': 0, 'about': 0, 'cruise': 0}
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', '_retired'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f)
            if '-to-' not in p[len(root):] or '/blog/' in p: continue
            try: h = open(p, encoding='utf-8').read()
            except Exception: continue
            i = h.find('<main'); j = h.rfind('</main>')
            if i < 0 or j < 0: i, j = 0, h.rfind('<footer') if '<footer' in h else len(h)
            body = h[i:j]
            b2, n = SEC.subn('', body); st['sec'] += n
            b2, n = ABOUT.subn(lambda m: m.group(1), b2); st['about'] += n
            h2 = h[:i] + b2 + h[j:]
            if False:
                h3 = re.sub(r'(<h4\b[^>]*>)Cruise ports(</h4>)(?!\s*<a)', r'\1<a href="/cruise-ports/">Cruise ports</a>\2', h2)
                if h3 != h2: st['cruise'] += 1; h2 = h3
            if h2 != h: ch.append((p, h2))
    print(k, 'changed', len(ch), st)
    if APPLY and ch:
        with tarfile.open(f'/root/px/focus2/{k}.tgz', 'w:gz') as t:
            for p, _ in ch: t.add(p)
        for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
print('APPLIED' if APPLY else 'DRY')
