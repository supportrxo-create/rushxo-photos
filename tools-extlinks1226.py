#!/usr/bin/env python3
# extlinks1226: replace generic "search for us" links with each brand's own listing.
# - google.com/search?q=<Brand...> -> the brand's Google Business Profile link (found on its own pages)
# - Bing / Yandex / Apple Maps *search* links (not listings) are removed
# --apply writes; backups /root/px/extlinks1226/<key>.tgz
import os, re, sys, glob, tarfile
APPLY = '--apply' in sys.argv
SITES = {
 'wfc': ('/var/www/woodfordchauffeurcars.co.uk', None),
 'banb': ('/docker/banburytaxis/site', 'https://g.page/r/CaJ74q4N3OLlECE/review'),
 'gat': ('/docker/gatwick-airporttaxis/site', 'https://g.page/r/CZPPfVBQZQWaEBM/review'),
 'glt': ('/docker/getlondontransfer/html', 'https://g.page/r/CeeviQVG6OnIEBM/'),
 'hlt': ('/docker/heathrowlicensedtaxis/html', 'https://g.page/r/CW1pmBj1DPgMEBM/review'),
 'lt247': ('/docker/lutontaxi247/html', 'https://g.page/r/Ccp1ATuGcISKEBM/review'),
 'ltt': ('/docker/lutontaxitransfers/html', 'https://g.page/r/CXwGEbvSRUNPEBM/review'),
 'totg': ('/docker/taxionthego/html', None),
 'ath': ('/docker/airporttaxihire/site', None),
 'don': ('/docker/taxidoncaster/site', None),
}
GEN = re.compile(r'<a\b[^>]*href="https?://(?:www\.bing\.com/search\?q=|yandex\.com/search/\?text=|maps\.apple\.com/\?q=)[^"]*"[^>]*>.*?</a>\s*(?:&middot;|·)?\s*', re.S | re.I)
GOOG = re.compile(r'(<a\b[^>]*href=")https?://www\.google\.com/search\?q=[^"]*("[^>]*>)(.*?)(</a>)', re.S | re.I)
os.makedirs('/root/px/extlinks1226', exist_ok=True)
for k, (root, gbp) in SITES.items():
    hits = []
    for p in glob.glob(root + '/**/*.html', recursive=True):
        if '.bak' in p: continue
        try: h = open(p, encoding='utf-8').read()
        except Exception: continue
        if 'search?q=' not in h and 'search/?text=' not in h and 'maps.apple.com/?q=' not in h: continue
        h2 = GEN.sub('', h)
        if gbp:
            h2 = GOOG.sub(lambda m: m.group(1) + gbp + m.group(2) + 'Google' + m.group(4), h2)
        else:
            h2 = GOOG.sub('', h2)
        if h2 != h: hits.append((p, h2))
    print(k, 'files', len(hits), [p[len(root):] for p, _ in hits[:4]])
    if APPLY and hits:
        with tarfile.open(f'/root/px/extlinks1226/{k}.tgz', 'w:gz') as t:
            for p, _ in hits: t.add(p)
        for p, h2 in hits: open(p, 'w', encoding='utf-8').write(h2)
print('APPLIED' if APPLY else 'DRY')
