#!/usr/bin/env python3
# gatcrumb1226: fix the Gatwick site route template.
# - Hero label <span class="tag"> set to the page's own route (was a stray "Bromley to Gatwick" etc).
# - In-page trail <p class="sm">: Gatwick-area routes > Taxis from {origin} (only if that hub exists) > page.
# - The BreadcrumbList JSON-LD made to match the visible trail.
# Dry by default; --apply writes; backup /root/px/gatcrumb1226.tgz
import os, re, sys, json, html as H, tarfile
ROOT = '/docker/gatwick-airporttaxis/site'; BASE = 'https://gatwick-airporttaxis.com'
APPLY = '--apply' in sys.argv
txt = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
hubs = {d[len('taxis-from-'):]: d for d in os.listdir(ROOT) if d.startswith('taxis-from-') and os.path.exists(f'{ROOT}/{d}/index.html')}
changed = []; st = dict(pages=0, tag=0, trail=0, ld=0)
for d in sorted(os.listdir(ROOT)):
    p = f'{ROOT}/{d}/index.html'
    if '-to-' not in d or not os.path.exists(p): continue
    h = open(p, encoding='utf-8').read(); h0 = h; st['pages'] += 1
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    if not m: continue
    name = txt(m.group(1))
    route = re.sub(r'\s+(Taxis?|Transfers?|Cabs?)$', '', name)
    origin = d.split('-to-')[0]
    url = f'/{d}/'
    crumbs = [('Home', '/'), ('Gatwick-area routes', '/gatwick-area-taxis/')]
    dest = re.sub(r'-(taxis?|transfers?|cabs?)$', '', d.split('-to-', 1)[1])
    town = origin if origin in hubs else dest if dest in hubs else None
    if town: crumbs.append((f'Taxis from {town.replace("-", " ").title()}', f'/{hubs[town]}/'))
    crumbs.append((name, url))
    # hero label
    h = re.sub(r'(<span class="tag">)[^<]*(</span>)', lambda mo: mo.group(1) + H.escape(route) + mo.group(2), h, count=1)
    if h != h0: st['tag'] += 1
    # visible trail (first <p class="sm"> holding a gatwick-area-taxis link, right before the h1)
    tm = re.search(r'<p class="sm"><a href="/gatwick-area-taxis/"[^>]*>.*?</p>', h, re.S)
    if tm:
        trail = '<p class="sm">' + ' › '.join(f'<a href="{u}" style="color:#4da6ff">{H.escape(n)}</a>' for n, u in crumbs[1:-1]) + f' › {H.escape(name)}</p>'
        if tm.group(0) != trail: h = h[:tm.start()] + trail + h[tm.end():]; st['trail'] += 1
    # JSON-LD breadcrumb
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(crumbs)]}
    new = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    lm = re.search(r'<script type="application/ld\+json">\s*\{[^<]*"@type"\s*:\s*"BreadcrumbList".*?</script>', h, re.S)
    if lm and lm.group(0) != new: h = h[:lm.start()] + new + h[lm.end():]; st['ld'] += 1
    if h != h0: changed.append((p, h))
print(st, 'files', len(changed), 'hubs', len(hubs))
if changed:
    p, h = changed[0]
    print(p); print(re.search(r'<span class="tag">[^<]*</span>', h).group(0)); print(re.search(r'<p class="sm"><a href="/gatwick-area-taxis/".*?</p>', h, re.S).group(0)[:300])
if APPLY and changed:
    with tarfile.open('/root/px/gatcrumb1226.tgz', 'w:gz') as t:
        for p, _ in changed: t.add(p)
    for p, h in changed: open(p, 'w', encoding='utf-8').write(h)
    print('APPLIED')
