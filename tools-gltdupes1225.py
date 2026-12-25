#!/usr/bin/env python3
"""GLT cannibalisation consolidation.
- Finds X-to-Y route families with -taxi/-transfer/-transfers/-airport-transfer variants;
  keeps the -taxi page (or the first variant if no -taxi), 301s the rest.
- Adds the uk-uber dupe manually. Hubs and non-route pages are never touched.
- Writes nginx 301s into default.conf, rewrites internal links, prunes sitemap.
- Sharpens CTR titles/metas on best-london-taxi-app + heathrow-express page.
- Cross-links the two O2 pages (distinct intents, kept separate).
Backups in /root/px/gltdupes/. Prints a full report; run nginx reload after.
"""
import re, os, glob, shutil

R = '/docker/getlondontransfer/html'
BK = '/root/px/gltdupes'
os.makedirs(BK, exist_ok=True)

SUF = ['-taxi', '-airport-transfer', '-transfer', '-transfers']
fam = {}
for f in glob.glob(R + '/*.html'):
    n = os.path.basename(f)[:-5]
    if '-to-' not in n:
        continue
    for s in SUF:
        if n.endswith(s):
            base = n[:-len(s)]
            fam.setdefault(base, {})[s] = n + '.html'
            break

redirects = {}  # loser -> winner
for base, d in sorted(fam.items()):
    if len(d) < 2:
        continue
    winner = d.get('-taxi') or d[sorted(d)[0]]
    for s, fn in d.items():
        if fn != winner:
            redirects[fn] = winner
redirects['uk-uber-available-heathrow.html'] = 'is-uber-available-heathrow.html'

print('families with dupes:', sum(1 for b, d in fam.items() if len(d) > 1))
for k, v in sorted(redirects.items()):
    print('301', k, '->', v)

# 1) nginx
conf = '/docker/getlondontransfer/nginx/default.conf'
s = open(conf).read()
lines = ''.join('    location = /%s { return 301 https://getlondontransfer.co.uk/%s; }\n' % (k, v)
                for k, v in sorted(redirects.items()) if '/* no */' not in k)
marker = '# glt-dupes301-20261225'
if marker not in s:
    anchor = None
    for cand in ['    location / {', '  location / {', 'location / {']:
        if cand in s:
            anchor = cand; break
    assert anchor, 'no location / anchor'
    shutil.copy2(conf, conf + '.bak-dupes-20261225')
    s = s.replace(anchor, marker + '\n' + lines + anchor, 1)
    open(conf, 'w').write(s)
    print('nginx conf updated')
else:
    print('nginx conf already has dupes block')

# 2) rewrite internal links + archive loser files (leave file; nginx 301 wins since location = beats try_files)
cnt = 0
for f in glob.glob(R + '/**/*.html', recursive=True):
    try:
        s = open(f, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    o = s
    for k, v in redirects.items():
        s = s.replace('href="/' + k + '"', 'href="/' + v + '"')
        s = s.replace("href='/" + k + "'", "href='/" + v + "'")
        s = s.replace('href="https://getlondontransfer.co.uk/' + k + '"',
                      'href="https://getlondontransfer.co.uk/' + v + '"')
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        cnt += 1
print('internal links rewritten in', cnt, 'files')

# 3) sitemap prune
sm = R + '/sitemap.xml'
s = open(sm).read()
o = s
for k in redirects:
    s = re.sub(r'<url>\s*<loc>https://getlondontransfer\.co\.uk/' + re.escape(k) + r'</loc>.*?</url>\s*', '', s, flags=re.S)
if s != o:
    shutil.copy2(sm, BK + '/sitemap.xml.bak-dupes')
    open(sm, 'w').write(s)
    print('sitemap pruned')
else:
    print('sitemap unchanged')

# 4) CTR fixes
def fix(path, newtitle, newmeta):
    p = R + '/' + path
    if not os.path.exists(p):
        print('MISS', path); return
    s = open(p, encoding='utf-8', errors='replace').read()
    o = s
    if newtitle:
        s = re.sub(r'<title>.*?</title>', '<title>' + newtitle + '</title>', s, count=1, flags=re.S)
    if newmeta:
        s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + newmeta + m.group(2), s, count=1)
    if s != o:
        shutil.copy2(p, BK + '/' + path.replace('/', '_') + '.bak')
        open(p, 'w', encoding='utf-8').write(s)
        print('ctr-fixed', path)

fix('best-london-taxi-app.html',
    'Best London Taxi App 2026: Uber vs Bolt vs FreeNow Compared (+ the Fixed-Fare Trick)',
    'We compare Uber, Bolt, FreeNow and Gett in London on price, surge and airport runs \u2014 and show when a prebooked fixed fare beats every app. Updated for 2026.')
fix('heathrow-express-vs-elizabeth-line-vs-piccadilly.html',
    'Heathrow Express vs Piccadilly Line vs Elizabeth Line (2026): Cost, Time & Luggage',
    'Heathrow Express vs the Piccadilly line vs the Elizabeth line \u2014 real 2026 fares, journey times, luggage space and when a fixed-fare taxi works out better door to door.')

# 5) O2 cross-links (distinct intents kept)
a = R + '/o2-arena-taxi.html'
b = R + '/the-o2-arena-taxi.html'
for src, dst, txt in [
    (a, '/the-o2-arena-taxi.html', 'Flying in for a show? See the nearest airport to The O2 and fixed taxi fares'),
    (b, '/o2-arena-taxi.html', 'Going to a concert? Book an O2 Arena pickup after the show'),
]:
    s = open(src, encoding='utf-8', errors='replace').read()
    if dst in s:
        print('o2 link exists', os.path.basename(src)); continue
    i = s.rfind('</body>')
    if i < 0: continue
    blk = '<p style="max-width:900px;margin:1.5rem auto;padding:.8rem 1rem;background:#14213d;border-radius:10px"><a href="' + dst + '" style="color:#d4a259;font-weight:700">' + txt + ' \u2192</a></p>'
    shutil.copy2(src, BK + '/' + os.path.basename(src) + '.bak-o2')
    open(src, 'w', encoding='utf-8').write(s[:i] + blk + s[i:])
    print('o2 crosslinked', os.path.basename(src))
print('GLTDUPES_DONE')
