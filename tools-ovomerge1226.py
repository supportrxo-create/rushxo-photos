#!/usr/bin/env python3
"""taxionthego.co.uk: merge 8 near-copy OVO Arena pages into their Wembley Stadium page (2026-12-26).

For each town: add an "OVO Arena Wembley shows" section to the Wembley page (wording taken
from the OVO page's own arena paragraph), 301 the OVO URL to the Wembley page in the nginx
red.map, repoint internal links, and drop the OVO URL from the sitemap.  OVO files are kept
(the redirect is checked before any file is served), so the change is reversible.
Usage: python3 tools-ovomerge1226.py [--apply]     Backups: /root/px/ovomerge1226/
"""
import os, re, sys, glob, shutil, time, html
U = '/var/www/taxionthego.co.uk'
RED = '/docker/taxionthego/nginx/rxtg/red.map'
BK = '/root/px/ovomerge1226'
APPLY = '--apply' in sys.argv
TOWNS = ['bexley', 'bluewater', 'erith', 'gravesend', 'sidcup', 'swanley', 'biggin-hill', 'west-wickham']
os.makedirs(BK, exist_ok=True)
rd = lambda p: open(p, encoding='utf-8', newline='').read()

def arena_text(h):
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', h)
    t = re.sub(r'<[^>]+>', '\n', t)
    t = html.unescape(re.sub(r'[ \t]+', ' ', t))
    sents = re.split(r'(?<=[.!?])\s+|\n+', t)
    keep = [s.strip() for s in sents if re.search(r'OVO Arena', s) and re.search(r'\b(shows?|doors|concerts?|gigs?|encore|curtain)\b', s, re.I)
            and 25 < len(s.strip()) < 260 and not re.search(r'[|£›?]|Price|Charges', s)]
    out = []
    for s in keep:
        if s not in out and not s.lower().startswith(('ovo arena wembley taxi', 'taxi to ovo')):
            out.append(s)
    return out[:4]

plan, problems = [], []
for t in TOWNS:
    ovo, wem = '/%s-to-ovo-arena-wembley-taxi' % t, '/%s-to-wembley-stadium-taxi' % t
    fo, fw = U + ovo + '.html', U + wem + '.html'
    if not (os.path.isfile(fo) and os.path.isfile(fw)):
        problems.append((t, 'missing file')); continue
    w = rd(fw)
    if 'id="ovo1226"' in w:
        problems.append((t, 'already merged')); continue
    sents = arena_text(rd(fo))
    name = t.replace('-', ' ').title()
    body = ''.join('<p>%s</p>' % html.escape(s) for s in sents) or '<p>The same pickup and drop-off planning applies to OVO Arena Wembley shows, next door to the stadium.</p>'
    sec = ('<section class="s" id="ovo1226"><div class="wrap"><h2>Going to an OVO Arena Wembley show from %s?</h2>%s'
           '<p>OVO Arena Wembley sits next to the stadium, so we use the same routes, drop-off and pickup points. Tell us it is an arena show when you book.</p></div></section>') % (html.escape(name), body)
    if w.count('</main>') != 1:
        problems.append((t, 'main count %d' % w.count('</main>'))); continue
    plan.append((t, ovo, wem, fw, w.replace('</main>', sec + '</main>'), len(sents)))

print('ready', len(plan), 'problems', problems)
for t, o, w_, _, _, n in plan:
    print(' ', o, '->', w_, '| arena sentences carried over:', n)

# internal links pointing at the OVO pages
links = {}
for f in glob.glob(U + '/**/*.html', recursive=True):
    if '.bak' in f:
        continue
    s = rd(f)
    for t, o, w_, *_ in plan:
        if ('href="%s"' % o in s) or ('href="%s.html"' % o in s):
            links.setdefault(f, []).append(t)
print('pages linking to OVO pages:', len(links))
if not APPLY or problems:
    print('dry run' if not problems else 'STOP: fix problems first'); sys.exit()

ts = time.strftime('%Y%m%d-%H%M%S')
files = [x[3] for x in plan] + list(links) + [RED, U + '/sitemap.xml']
os.system('tar czf %s/before-%s.tgz -P %s' % (BK, ts, ' '.join("'%s'" % f for f in sorted(set(files)))))
print('backup', '%s/before-%s.tgz' % (BK, ts))

def write(f, s):
    st = os.stat(f); open(f, 'w', encoding='utf-8', newline='').write(s); os.chown(f, st.st_uid, st.st_gid)

for t, o, w_, fw, new, _ in plan:
    write(fw, new)
for f in links:
    s = rd(f)
    for t, o, w_, *_ in plan:
        s = s.replace('href="%s.html"' % o, 'href="%s"' % w_).replace('href="%s"' % o, 'href="%s"' % w_)
    # the same link twice in one list after repointing: keep the first
    s = re.sub(r'(<li><a href="(/[a-z0-9-]+-to-wembley-stadium-taxi)">[^<]*</a></li>)((?:(?!</ul>).)*?)<li><a href="\2">[^<]*</a></li>', r'\1\3', s, flags=re.S)
    write(f, s)
r = rd(RED)
add = ''.join('"%s" "%s";\n"%s.html" "%s";\n' % (o, w_, o, w_) for t, o, w_, *_ in plan if '"%s"' % o not in r)
write(RED, r.rstrip('\n') + '\n# 2026-12-26 OVO pages merged into Wembley pages\n' + add)
sm = rd(U + '/sitemap.xml')
n0 = sm.count('<url>')
for t, o, *_ in plan:
    sm = re.sub(r'<url>\s*<loc>https://taxionthego\.co\.uk%s(\.html)?</loc>.*?</url>\s*' % re.escape(o), '', sm, flags=re.S)
write(U + '/sitemap.xml', sm)
print('merged', len(plan), '| links repointed in', len(links), 'pages | red.map +%d | sitemap %d -> %d' % (add.count('\n') // 1, n0, sm.count('<url>')))
