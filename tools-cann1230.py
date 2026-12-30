#!/usr/bin/env python3
"""Portfolio cannibalisation fixes, 30 Dec (evidence: user's GSC screenshots and
exports). Per the scope-separation playbook: pick the winner, de-optimise the
competing page's title for that query, canonicalise true duplicates, and link
losers to the winner with the exact anchor. Plus an ordered-token twin scan
(taxi/transfer/chauffeur suffix variants, same direction) that consolidates
self-canonical duplicates to the better-linked twin.
Undo: /root/px/cann1230.jsonl"""
import os, re, json, sys
from collections import defaultdict

APPLY = '--apply' in sys.argv
undo = open('/root/px/cann1230.jsonl', 'a') if APPLY else None
changed = []

def load(p):
    return open(p, encoding='utf-8').read()

def save(p, s, note):
    changed.append((p, note))
    if APPLY:
        undo.write(json.dumps({'path': p, 'note': note}) + '\n')
        open(p, 'w', encoding='utf-8').write(s)

def set_title(s, new):
    s = re.sub(r'<title>.*?</title>', '<title>' + new + '</title>', s, 1, re.S)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
               r'\g<1>' + new.replace('&amp;', '&').replace('&ndash;', '-') + r'\g<2>', s, 1)
    return s

def set_canonical(s, url):
    s2 = re.sub(r'(rel="canonical" href=")[^"]*(")', r'\g<1>' + url + r'\g<2>', s, 1)
    if s2 == s:
        s2 = re.sub(r'(href=")[^"]*(" rel="canonical")', r'\g<1>' + url + r'\g<2>', s, 1)
    return s2

def insert_after_h1(s, html):
    i = s.find('</h1>')
    if i < 0:
        return s
    j = i + len('</h1>')
    return s[:j] + html + s[j:]

G = '/docker/getlondontransfer/html'
L = '/docker/lutontaxitransfers/html'

# ---------- GLT cluster 1: luton to gatwick ----------
link_lg = ('<p class="cx1230"><a href="/luton-to-gatwick-taxi.html"><strong>'
           'Want the fixed-price Luton to Gatwick taxi from &pound;203? '
           'See fares and book &rarr;</strong></a></p>')
p = G + '/luton-to-gatwick-transfer.html'
s = load(p)
s = set_title(s, 'Pre-Booked Car Between Luton and Gatwick Airports | Get London Transfer')
s = s.replace('<h1>Luton to Gatwick Transfer \u2014 Fixed Price, Meet &amp; Greet',
              '<h1>Between Luton and Gatwick Airports by Pre-Booked Car', 1)
if 'cx1230' not in s:
    s = insert_after_h1(s, link_lg)
save(p, s, 'GLT lg-transfer de-opt')

p = G + '/luton-to-gatwick.html'
s = load(p)
s = set_title(s, 'Luton&ndash;Gatwick Airport Connection Guide | Get London Transfer')
s = s.replace('<h1>Luton to Gatwick Transfers',
              '<h1>Connecting Between Luton and Gatwick Airports', 1)
if 'cx1230' not in s:
    s = insert_after_h1(s, link_lg)
save(p, s, 'GLT lg de-opt')

# ---------- GLT cluster 2: stansted x3 ----------
link_st = ('<p class="cx1230"><a href="/stansted-airport-transfers.html"><strong>'
           'Stansted airport transfers from &pound;160 &mdash; fares and booking &rarr;'
           '</strong></a></p>')
p = G + '/cities/stansted-airport/index.html'
s = load(p)
s = set_title(s, 'Stansted Airport: Routes We Drive | Get London Transfer')
s = set_canonical(s, 'https://getlondontransfer.co.uk/stansted-airport-transfers.html')
if 'cx1230' not in s:
    s = insert_after_h1(s, link_st)
save(p, s, 'GLT cities/stansted-airport consolidate')

p = G + '/cities/stansted/index.html'
s = load(p)
s = set_title(s, 'Stansted Area Pickups &amp; Local Routes | Get London Transfer')
if 'cx1230' not in s:
    s = insert_after_h1(s, link_st)
save(p, s, 'GLT cities/stansted de-opt')

# ---------- GLT cluster 3: heathrow pickup blogs ----------
p = G + '/blog/heathrow-terminal-2-3-pickup-guide.html'
s = load(p)
s = set_canonical(s, 'https://getlondontransfer.co.uk/blog/heathrow-airport-pickup-meeting-points.html')
s = set_title(s, 'Heathrow Terminals 2 &amp; 3: Driver Meeting Notes | Get London Transfer')
save(p, s, 'GLT T2-3 blog consolidate')

# ---------- GLT cluster 4: gatwick to heathrow ----------
link_gh = ('<p class="cx1230"><a href="/gatwick-to-heathrow-taxi.html"><strong>'
           'Fixed-price Gatwick to Heathrow taxi &mdash; fares and booking &rarr;'
           '</strong></a></p>')
p = G + '/gatwick-to-heathrow-transfer.html'
s = load(p)
s = set_title(s, 'Pre-Booked Car Between Gatwick and Heathrow | Get London Transfer')
s = set_canonical(s, 'https://getlondontransfer.co.uk/gatwick-to-heathrow-taxi.html')
if 'cx1230' not in s:
    s = insert_after_h1(s, link_gh)
save(p, s, 'GLT gh-transfer de-opt')

p = G + '/blog/gatwick-to-heathrow-airport-transfer.html'
s = load(p)
s = set_title(s, 'How to Get from Gatwick to Heathrow: Options Compared | Get London Transfer')
if 'cx1230' not in s:
    s = insert_after_h1(s, link_gh)
save(p, s, 'GLT gh blog de-opt')

# ---------- LTT: gatwick hub vs route page ----------
p = L + '/luton-to-gatwick-airport-taxi/index.html'
if os.path.isfile(p):
    s = load(p)
    s = set_title(s, 'Luton to Gatwick Transfer &#8212; Fixed Price, Door-to-Door | Luton Taxi Transfers')
    m = re.search(r'(<h1[^>]*>).*?(</h1>)', s, re.S)
    if m:
        s = s[:m.start()] + m.group(1) + 'Luton to Gatwick transfer &#8212; fixed price, door-to-door' + m.group(2) + s[m.end():]
    dm = re.search(r'(<meta name="description" content=")[^"]*(")', s)
    if dm:
        s = s[:dm.start()] + dm.group(1) + 'Luton to Gatwick transfer at a fixed price: one price per car, pre-booked, door-to-door, any hour. Free quote in seconds.' + dm.group(2) + s[dm.end():]
    save(p, s, 'LTT luton-gatwick exact-match title')

p = L + '/hubs/london-airports/gatwick-airport/index.html'
if os.path.isfile(p):
    s = load(p)
    s = set_title(s, 'Gatwick Airport Cars from Luton, Dunstable &amp; Nearby Towns | Luton Taxi Transfers')
    if 'cx1230' not in s:
        s = insert_after_h1(s, '<p class="cx1230"><a href="/luton-to-gatwick-airport-taxi/"><strong>Luton to Gatwick transfer &mdash; fixed price, door-to-door &rarr;</strong></a></p>')
    save(p, s, 'LTT gatwick hub de-opt')

# ---------- WFC twin scan: same-direction taxi/transfer/chauffeur variants ----------
W = '/var/www/woodfordchauffeurcars.co.uk'
STOP = {'taxi', 'transfer', 'transfers', 'chauffeur', 'chauffeurs', 'private'}
SKIPD = {'assets', '_retired_pages', 'es', 'live', 'blog', 'corporate-admin', 'booking', 'img'}
groups = defaultdict(list)
for dp, ds, fs in os.walk(W):
    ds[:] = [d for d in ds if d not in SKIPD]
    for f in fs:
        if not f.endswith('.html'):
            continue
        rel = os.path.join(dp, f).replace(W, '')
        slug = rel[:-5].replace('/index', '')
        toks = tuple(t for t in re.split(r'[-/]', slug.strip('/')) if t and t not in STOP)
        if toks:
            groups[toks].append(rel)
dups = {k: v for k, v in groups.items() if len(v) > 1}
# count inbound links per candidate
cand = {rel for v in dups.values() for rel in v}
href = {rel: ('/' + rel.strip('/').replace('/index.html', '/')) if rel.endswith('/index.html') else rel for rel in cand}
counts = dict.fromkeys(cand, 0)
for dp, ds, fs in os.walk(W):
    ds[:] = [d for d in ds if d not in SKIPD - {'blog'}]
    for f in fs:
        if not f.endswith('.html'):
            continue
        try:
            t = open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        for rel in cand:
            if 'href="' + href[rel] + '"' in t:
                counts[rel] += 1
print('WFC twin groups:', len(dups))
for k, v in sorted(dups.items()):
    v2 = sorted(v, key=lambda r: -counts[r])
    winner, losers = v2[0], v2[1:]
    wurl = 'https://www.woodfordchauffeurcars.co.uk' + href[winner]
    for lo in losers:
        p = W + lo
        s = load(p)
        lurl_path = href[lo]
        # only touch losers that are currently self-canonical
        m = re.search(r'rel="canonical" href="([^"]*)"|href="([^"]*)" rel="canonical"', s)
        cur = (m.group(1) or m.group(2)) if m else ''
        if not cur:
            print('no canonical tag:', lo)
        elif lurl_path in cur:          # self-canonical duplicate -> consolidate
            s2 = set_canonical(s, wurl)
            if s2 != s:
                save(p, s2, f'WFC canonical {lo} -> {href[winner]} (links {counts[lo]} vs {counts[winner]})')
        elif href[winner] in cur:
            pass                         # already points at the winner
        else:
            print('already canonicalised elsewhere:', lo, '->', cur)
    print('GROUP', ' | '.join(v2), '=> winner', winner)

print(('APPLIED' if APPLY else 'DRY RUN') + f' | files changed: {len(changed)}')
for p, n in changed:
    print(' *', n)
