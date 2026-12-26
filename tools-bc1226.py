#!/usr/bin/env python3
# bc1226: add Home > {Airport hub | Routes} > Page breadcrumbs to route pages that have none.
# JSON-LD BreadcrumbList when missing; a visible crumb trail when the page has none.
# Usage: --only=gat,hlt  --apply ; backups /root/px/bc1226/<key>.tgz
import os, re, sys, json, html as H, tarfile
SITES = {'gat': ('/docker/gatwick-airporttaxis/site', 'https://gatwick-airporttaxis.com'),
         'hlt': ('/docker/heathrowlicensedtaxis/html', 'https://heathrowlicensedtaxis.co.uk'),
         'lt247': ('/docker/lutontaxi247/html', 'https://lutontaxi247.com'),
         'ltt': ('/docker/lutontaxitransfers/html', 'https://lutontaxitransfers.co.uk'),
         'totg': ('/docker/taxionthego/html', 'https://taxionthego.co.uk'),
         'don': ('/docker/taxidoncaster/site', 'https://taxidoncaster.com')}
AIR = ['heathrow', 'gatwick', 'stansted', 'luton', 'london-city', 'southend', 'birmingham', 'manchester', 'bristol', 'southampton', 'doncaster']
APPLY = '--apply' in sys.argv
only = next((a.split('=', 1)[1].split(',') for a in sys.argv if a.startswith('--only=')), list(SITES))
txt = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
MARK = '<!--bc1226-->'

def hubs(root):
    out = {}
    names = sorted(os.listdir(root))
    for a in AIR:
        for pat in (rf'^{a}-airport-(taxis?|transfers?|cabs?)$', rf'^{a}-airport$', rf'^{a}-(taxis?|transfers?)$', rf'^{a}-airport-(taxis?|transfers?)\.html$'):
            m = [n for n in names if re.match(pat, n) and (os.path.isdir(f'{root}/{n}') and os.path.exists(f'{root}/{n}/index.html') or n.endswith('.html'))]
            if m:
                n = m[0]; out[a] = '/' + (n if n.endswith('.html') else n + '/'); break
    for n in ('routes', 'transfers', 'airport-transfers', 'taxi-routes'):
        if os.path.exists(f'{root}/{n}/index.html'): out['_routes'] = f'/{n}/'; break
    return out

def hubname(a): return a.replace('-', ' ').title().replace('London City', 'London City') + ' Airport transfers'

for k in only:
    root, base = SITES[k]; hb = hubs(root)
    print(k, 'hubs', hb)
    files = []; stats = dict(route=0, ld=0, vis=0, nocat=0)
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', 'assets', 'wp-', 'img', 'images', 'css', 'js'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f); rel = p[len(root):]
            if '-to-' not in rel: continue
            h = open(p, encoding='utf-8', errors='ignore').read()
            if MARK in h or 'noindex' in h[:5000]: continue
            stats['route'] += 1
            url = rel[:-len('index.html')] if rel.endswith('/index.html') else rel
            slug = url.strip('/').split('/')[-1].replace('.html', '')
            m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
            name = txt(m.group(1)) if m else slug.replace('-', ' ').title()
            name = re.sub(r'\s*[|\u2014–-]\s*(From|Fixed|£).*$', '', name)[:80]
            cat = None
            if k == 'gat':
                town = slug.split('-to-')[0]
                if os.path.exists(f'{root}/taxis-from-{town}/index.html'): cat = (f'/taxis-from-{town}/', f'Taxis from {town.replace("-", " ").title()}')
                elif 'gatwick' in slug and os.path.exists(f'{root}/gatwick-area-taxis/index.html'): cat = ('/gatwick-area-taxis/', 'Gatwick area taxis')
                else: cat = ('/site-map/', 'All routes')
            elif k == 'lt247':
                cat = ('/airport-taxis/', 'Airport taxis') if re.search(r'airport|luton', slug) else ('/long-distance-taxis/', 'Long-distance taxis')
            air = next((a for a in AIR if re.search(rf'(^|-){a}(-|$)', slug) and a in hb), None)
            if cat: pass
            elif air: cat = (hb[air], hubname(air))
            else: cat = (hb['_routes'], 'All routes') if '_routes' in hb else None
            if False: cat = (hb[air], hubname(air)) if air else (hb['_routes'], 'All routes') if '_routes' in hb else None
            if not cat: stats['nocat'] += 1
            crumbs = [('Home', '/')] + ([(cat[1], cat[0])] if cat and cat[0] != url else []) + [(name, url)]
            h2 = h
            if '"BreadcrumbList"' not in h:
                ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": n, "item": base + u} for i, (n, u) in enumerate(crumbs)]}
                h2 = h2.replace('</head>', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head>', 1)
                stats['ld'] += 1
            if not re.search(r'<(nav|ol|div|p)[^>]*(breadcrumb|crumb|bc\b|bd)[^>]*>', h, re.I):
                trail = ' &rsaquo; '.join(f'<a href="{u}" style="color:inherit">{H.escape(n)}</a>' for n, u in crumbs[:-1]) + f' &rsaquo; <span aria-current="page">{H.escape(crumbs[-1][0])}</span>'
                nav = f'{MARK}<nav class="breadcrumb bc1226" aria-label="Breadcrumb" style="max-width:1100px;margin:10px auto;padding:0 16px;font-size:13px;opacity:.85">{trail}</nav>'
                hi = h2.find('</header>')
                if hi > 0: h2 = h2[:hi + 9] + nav + h2[hi + 9:]
                else:
                    bi = re.search(r'<body[^>]*>', h2)
                    if bi: h2 = h2[:bi.end()] + nav + h2[bi.end():]
                stats['vis'] += 1
            elif h2 != h:
                h2 = h2.replace('</head>', MARK + '</head>', 1)
            if h2 != h: files.append((p, h2))
    print(k, stats, 'changes', len(files))
    if files: print('   e.g.', files[0][0])
    if APPLY and files:
        os.makedirs('/root/px/bc1226', exist_ok=True)
        with tarfile.open(f'/root/px/bc1226/{k}.tgz', 'w:gz') as t:
            for p, _ in files: t.add(p)
        for p, h2 in files: open(p, 'w', encoding='utf-8').write(h2)
        print(k, 'APPLIED')
