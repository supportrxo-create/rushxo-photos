#!/usr/bin/env python3
# rxconsol1226: remove canonical conflicts + keyword cannibalisation on rushxo.co.uk
# Groups indexable/noindex/canonicalised pages that target the same query
# (normalised slug: -taxi/-transfer(s)/-hotel-taxi suffixes, "-airport", london-city~lcy,
#  postcode tokens), picks one winner per group (indexable > most inlinks > most words),
# and 301s every other member to the winner. Also:
#  - pages whose canonical points to another live page -> 301 to that page (consolidation)
#  - pages canonicalised to "/" that are unique -> canonical fixed to self
# Writes 301s into rescue-301.map (served first), removes losers from restored-pages.map
# and all sitemaps. Dry run default; --apply writes. Backups /root/px/rxconsol1226/.
import json, os, re, sys, glob, shutil, collections, urllib.parse as U, time
RX = '/var/www/rushxo.co.uk'; APPLY = '--apply' in sys.argv
MAPD = '/etc/apache2/rushxo-couk'; BK = '/root/px/rxconsol1226'; os.makedirs(BK, exist_ok=True)
C = json.load(open('/root/px/rxcrawl1226/crawl.json')); P = C['pages']
live = {p: r for p, r in P.items() if r.get('s') == 200 and p.endswith('.html')}
inl = collections.Counter(n for p, r in P.items() if r.get('s') == 200 for n in r.get('links', []))
PROTECT = re.compile(r'^/(index|rushxo-booking|whatsapp|privacy|terms|contact|about|blog|routes|all-journeys|all-routes|site-index.*|sitemap.*)\.html$')
def key(p):
    s = p[1:-5]
    s = re.sub(r'-(hotel-taxi|taxi|transfers?|airport-transfers?|private-transfer|chauffeur-service)$', '', s)
    s = s.replace('london-city-airport', 'lcy').replace('london-city', 'lcy')
    s = re.sub(r'-airport\b', '', s)
    s = re.sub(r'-(?!t\d)[a-z]{1,2}\d{1,2}[a-z]?(?=-|$)', '', s)   # postcode tokens
    s = s.replace('heathrow-lhr', 'heathrow').replace('gatwick-lgw', 'gatwick').replace('stansted-stn', 'stansted').replace('luton-ltn', 'luton')
    return s
def canon_path(r):
    c = r.get('c') or ''
    if not c: return None
    u = U.urlparse(c)
    if u.netloc and u.netloc not in ('rushxo.co.uk', 'www.rushxo.co.uk'): return None
    return u.path or '/'
def score(p):
    r = live[p]
    return (0 if r.get('ni') else 1, inl[p], r.get('w', 0))
redir = {}; fixself = []
# 1) canonical-to-other consolidations
for p, r in live.items():
    cp = canon_path(r)
    if not cp or cp == p or PROTECT.match(p): continue
    if cp == '/':
        if r.get('w', 0) >= 400: fixself.append(p)
        continue
    if cp in live and not live[cp].get('ni'):
        redir[p] = cp
# 2) cannibal groups
groups = collections.defaultdict(list)
for p in live:
    if p in redir or PROTECT.match(p): continue
    k = key(p)
    if '-to-' not in k and not re.search(r'(taxi|transfer)', p): continue
    groups[k].append(p)
cgroups = {k: v for k, v in groups.items() if len(v) > 1}
for k, v in cgroups.items():
    win = max(v, key=score)
    for p in v:
        if p != win: redir[p] = win
# resolve chains / loops
def fin(p, n=0):
    t = redir.get(p)
    return p if t is None or n > 5 else fin(t, n + 1)
redir = {p: fin(p) for p in redir}
redir = {p: t for p, t in redir.items() if p != t}
print('canonical consolidations:', sum(1 for p in redir if canon_path(live[p]) not in (None, p, '/')))
print('cannibal groups:', len(cgroups), 'pages merged:', len([p for v in cgroups.values() for p in v]) - len(cgroups))
print('total 301s:', len(redir), '| canonical->self fixes:', len(fixself))
ex = list(cgroups.items())[:12]
for k, v in ex: print('  group', k, '| keep', max(v, key=score), '| merge', [x for x in v if x != max(v, key=score)][:4])
print('  selfcanon', fixself[:6])
if not APPLY: sys.exit(0)
ts = time.strftime('%Y%m%d-%H%M')
# rescue map (first layer) + restored-pages cleanup
for mp in ('rescue-301.map', 'restored-pages.map'): shutil.copy2(os.path.join(MAPD, mp), os.path.join(BK, mp + '.' + ts))
rm = open(os.path.join(MAPD, 'rescue-301.map')).read().splitlines()
have = {l.split(' ')[0] for l in rm if l.strip() and not l.startswith('#')}
add = ['%s https://rushxo.co.uk%s' % (p, t) for p, t in sorted(redir.items()) if p not in have]
open(os.path.join(MAPD, 'rescue-301.map'), 'a').write('\n# rxconsol1226\n' + '\n'.join(add) + '\n')
rp = open(os.path.join(MAPD, 'restored-pages.map')).read().splitlines()
open(os.path.join(MAPD, 'restored-pages.map'), 'w').write('\n'.join(l for l in rp if l.split(' ')[0] not in redir) + '\n')
# sitemaps
gone = set(redir)
for f in glob.glob(RX + '/sitemap*.xml'):
    s = open(f, encoding='utf-8', errors='replace').read()
    if '<urlset' not in s: continue
    blocks = re.findall(r'(?s)<url>.*?</url>', s)
    keep = [b for b in blocks if not any(('rushxo.co.uk%s<' % g) in b or ('rushxo.co.uk%s ' % g) in b for g in gone)]
    if len(keep) != len(blocks):
        shutil.copy2(f, os.path.join(BK, os.path.basename(f) + '.' + ts))
        head = s[:s.find('<url>')]
        open(f, 'w').write(head + ''.join(keep) + '</urlset>\n'); print('  sitemap', os.path.basename(f), '-%d' % (len(blocks) - len(keep)))
# self canonical fixes
for p in fixself:
    f = os.path.join(RX, p.lstrip('/'))
    h = open(f, encoding='utf-8', errors='replace').read()
    h2 = re.sub(r'(<link\s+rel=["\']canonical["\']\s+href=["\'])[^"\']*', lambda m: m[1] + 'https://rushxo.co.uk' + p, h, count=1, flags=re.I)
    if h2 != h: shutil.copy2(f, os.path.join(BK, os.path.basename(f))); open(f, 'w').write(h2)
json.dump(redir, open(os.path.join(BK, 'redirects.json'), 'w'), indent=0)
print('written: +%d rescue 301s; restored-pages cleaned; %d self-canonicals' % (len(add), len(fixself)))
