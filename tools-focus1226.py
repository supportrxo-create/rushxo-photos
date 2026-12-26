#!/usr/bin/env python3
# focus1226: strip sitewide dilution.
#  1) external satellite / off-topic links (wordpress, tumblr, quora, mapquest) removed everywhere
#  2) duplicate external profile links inside the footer (same URL twice) -> keep first
#  3) Luton brands: footer links to individual non-Luton airports / cruise ports removed (hub links kept)
# --apply writes; backups /root/px/focus1226/<key>.tgz
import os, re, sys, tarfile
APPLY = '--apply' in sys.argv
SITES = {'ath': '/docker/airporttaxihire/site', 'banb': '/docker/banburytaxis/site', 'gat': '/docker/gatwick-airporttaxis/site',
         'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'totg': '/docker/taxionthego/html', 'wfc': '/var/www/woodfordchauffeurcars.co.uk', 'don': '/docker/taxidoncaster/site'}
SAT = r'https?://[^"]*(?:\.wordpress\.com|\.tumblr\.com|\.quora\.com|mapquest\.com)[^"]*'
FOOT_OFF = {
 'ltt': r'/(?:cruise-ports/(?:tilbury|portsmouth|dover|harwich|southampton)|airports/(?:gatwick|heathrow|london-city)-airport)/',
 'lt247': r'/airport-taxis/(?:gatwick|heathrow|stansted|london-city)/',
}
SEP = r'\s*(?:&middot;|&#183;|·|\|)?\s*'
def drop_links(seg, hrefpat):
    n0 = len(seg)
    seg = re.sub(r'<li\b[^>]*>\s*<a\b[^>]*href="' + hrefpat + r'"[^>]*>.*?</a>\s*</li>\s*', '', seg, flags=re.S)
    seg = re.sub(r'<a\b[^>]*href="' + hrefpat + r'"[^>]*>.*?</a>' + SEP, '', seg, flags=re.S)
    return seg, n0 != len(seg)
def dedupe_ext(seg):
    seen = set()
    def f(m):
        u = m.group(1).rstrip('/')
        if u in seen: return ''
        seen.add(u); return m.group(0)
    return re.sub(r'<a\b[^>]*href="(https?://(?:www\.)?(?:x\.com|twitter\.com|instagram\.com|facebook\.com|linkedin\.com|youtube\.com|threads\.com|threads\.net|tiktok\.com|pinterest\.[a-z.]+)/[^"]*)"[^>]*>.*?</a>' + SEP, f, seg, flags=re.S)
os.makedirs('/root/px/focus1226', exist_ok=True)
for k, root in SITES.items():
    ch = []; stats = {'sat': 0, 'dup': 0, 'foot': 0}
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', '_retired'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f)
            try: h = open(p, encoding='utf-8').read()
            except Exception: continue
            h2, c = drop_links(h, SAT)
            if c: stats['sat'] += 1
            i = h2.rfind('<footer')
            if i >= 0:
                head, foot = h2[:i], h2[i:]
                f2 = dedupe_ext(foot)
                if f2 != foot: stats['dup'] += 1
                if k in FOOT_OFF:
                    f2, c = drop_links(f2, FOOT_OFF[k])
                    if c: stats['foot'] += 1
                h2 = head + f2
            if h2 != h: ch.append((p, h2))
    print(k, 'changed', len(ch), stats)
    if APPLY and ch:
        with tarfile.open(f'/root/px/focus1226/{k}.tgz', 'w:gz') as t:
            for p, _ in ch: t.add(p)
        for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
print('APPLIED' if APPLY else 'DRY')
