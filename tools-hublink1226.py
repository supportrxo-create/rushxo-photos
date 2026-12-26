#!/usr/bin/env python3
# hublink1226: make new destination hubs discoverable by crawling alone.
#  1) a link to the hub on EVERY page, next to the existing site-map link (<!--smap1226-->)
#  2) each new route page gets "More routes" links to 8 sister pages from the same hub
# --apply writes; backups /root/px/hublink1226/<key>.tgz
import os, re, sys, tarfile
APPLY = '--apply' in sys.argv
S = {
 'lt247': ('/docker/lutontaxi247/html', ['/luton-airport-destinations/'], 'All Luton Airport destinations'),
 'ltt': ('/docker/lutontaxitransfers/html', ['/luton-airport-destinations/'], 'All Luton Airport destinations'),
 'gat': ('/docker/gatwick-airporttaxis/site', ['/gatwick-airport-destinations/'], 'All Gatwick Airport destinations'),
 'hlt': ('/docker/heathrowlicensedtaxis/html', ['/heathrow-destinations/'], 'All Heathrow destinations'),
 'ath': ('/docker/airporttaxihire/site', ['/heathrow-destinations/', '/gatwick-destinations/'], 'Heathrow and Gatwick destinations'),
 'banb': ('/docker/banburytaxis/site', ['/banbury-destinations/'], 'All Banbury destinations'),
 'don': ('/docker/taxidoncaster/site', ['/doncaster-destinations/'], 'All Doncaster destinations'),
 'wfc': ('/var/www/woodfordchauffeurcars.co.uk', ['/southampton-cruise-transfers.html'], 'All Southampton cruise transfers'),
}
os.makedirs('/root/px/hublink1226', exist_ok=True)
for k, (root, hubs, label) in S.items():
    # sister lists from hub pages
    groups = []
    for hp in hubs:
        f = root + hp + ('index.html' if hp.endswith('/') else '')
        if not os.path.exists(f): continue
        h = open(f, encoding='utf-8').read()
        seg = h[h.find('wfcnew1226'):h.find('</section>', h.find('wfcnew1226'))] if k == 'wfc' else h
        links = re.findall(r'<li><a href="(/[^"]+)">([^<]+)</a>', seg)
        groups.append(links)
    sib = {}
    for links in groups:
        for i, (u, t) in enumerate(links):
            sib[u] = [x for x in (links[i + 1:] + links[:i])][:8]
    hublinks = ' · '.join(f'<a href="{hp}">{label if len(hubs) == 1 else ("Heathrow destinations" if "heathrow" in hp else "Gatwick destinations")}</a>' for hp in hubs)
    ch = []; nf = nr = 0
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', '_retired', 'assets', 'img', 'images', 'css', 'js'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f)
            h = open(p, encoding='utf-8', errors='ignore').read(); h2 = h
            if 'hublink1226' not in h2 and '<!--smap1226-->' in h2:
                h2 = h2.replace('<!--smap1226-->', f'<!--hublink1226--><p style="text-align:center;margin:.4rem 0">{hublinks}</p><!--smap1226-->', 1); nf += 1
            url = '/' + os.path.relpath(p, root).replace('index.html', '')
            if url in sib and 'sib1226' not in h2:
                blk = '<!--sib1226--><section style="max-width:960px;margin:1.2rem auto;padding:0 1rem"><h2>More routes</h2><p>' + ' · '.join(f'<a href="{u}">{t}</a>' for u, t in sib[url]) + '</p></section>'
                i = h2.rfind('</main>')
                if i > 0: h2 = h2[:i] + blk + h2[i:]; nr += 1
            if h2 != h: ch.append((p, h2))
    print(k, 'sisters', len(sib), 'footer', nf, 'related', nr, 'changed', len(ch))
    if APPLY and ch:
        with tarfile.open(f'/root/px/hublink1226/{k}.tgz', 'w:gz') as t:
            for p, _ in ch: t.add(p)
        for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
print('APPLIED' if APPLY else 'DRY')
