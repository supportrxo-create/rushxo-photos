#!/usr/bin/env python3
# rxseofix1226: mechanical sitewide SEO fixes for rushxo.co.uk, driven by
# /root/px/rxcrawl1226/crawl.json (from tools-rxcrawl1226.py).
#  A links    : rewrite internal hrefs that hit a 301 to the final 200 URL (chains resolved)
#  B desc     : trim descriptions >165 to <=158 at a sentence/word boundary
#  C title    : shorten titles >65 by dropping redundant trailing segments
#  D nodesc   : add description from the page's first <main> paragraph
#  E canon    : add missing self canonical; repoint canonicals whose target isn't 200
#  F h1       : no h1 -> first <h2> in <main> becomes h1; extra h1s -> h2
#  G schema   : add BreadcrumbList JSON-LD where a page has no JSON-LD at all
#  H duptitle : prefix origin name for duplicate-title route pages
#  I utility  : noindex,follow on utility/embed pages (widgets, bots, portals)
# Dry run by default (prints counts + samples); --apply writes. Backup per file to
# /root/px/rxseofix1226/<md5>-<name> before first change.
import json, os, re, sys, html, hashlib, shutil, collections, urllib.parse as U
RX = '/var/www/rushxo.co.uk'; BASE = 'https://rushxo.co.uk'
APPLY = '--apply' in sys.argv
ONLY = next((set(a.split('=', 1)[1].split(',')) for a in sys.argv if a.startswith('--only=')), None)
BK = '/root/px/rxseofix1226'; os.makedirs(BK, exist_ok=True)
C = json.load(open('/root/px/rxcrawl1226/crawl.json')); P = C['pages']; I = C['issues']
def on(k): return ONLY is None or k in ONLY
# ---- redirect map with chain resolution ----
red = {}
for p, r in P.items():
    if r['s'] in (301, 302, 307, 308) and r.get('l'):
        t = U.urlparse(r['l']); red[p] = (t.path or '/') + ('#' + t.fragment if t.fragment else '')
def final(p, n=0):
    q = red.get(p)
    if q is None or n > 6: return p
    base = q.split('#')[0]
    return final(base, n + 1) + ('#' + q.split('#', 1)[1] if '#' in q and base not in red else '')
redmap = {p: final(p) for p in red}
redmap = {p: t for p, t in redmap.items() if P.get(t.split('#')[0], {}).get('s') == 200}
UTIL = re.compile(r'(widget-embed|voice-bot|booking-bot|rushxo-website|customer-portal|-pre-20\d{6}|^/languages/$)')
dupgroups = I.get('dup_title_groups', [])
dupset = {p: g for g in dupgroups for p in g}
def path_to_file(p):
    if p.endswith('/'): f = os.path.join(RX, p.strip('/'), 'index.html')
    else: f = os.path.join(RX, p.lstrip('/'))
    return f if os.path.isfile(f) else None
def pretty(slug):
    w = slug.replace('-', ' ').title()
    for a, b in [(' To ', ' to '), (' And ', ' and '), (' Of ', ' of '), (' The ', ' the ')]: w = w.replace(a, b)
    return w
def trim_desc(d, lim=158):
    d = re.sub(r'\s+', ' ', d).strip()
    if len(d) <= lim: return d
    cut = d[:lim]
    m = max(cut.rfind('. '), cut.rfind('! '), cut.rfind('? '))
    if m >= 60: return cut[:m + 1]
    c = cut.rfind(', ')
    if c >= 90: return cut[:c] + '.'
    cut = cut[:cut.rfind(' ')].rstrip(' ,;:-\u2014\u2013')
    return cut + '\u2026'
SUFFIX_DROP = [r'\s*\|\s*Rushxo\s*$', r'\s*\|\s*Fixed[- ]Fare[^|]*$', r'\s*\|\s*Pre-?Book[^|]*$', r'\s*\|\s*24/7[^|]*$', r'\s*\|\s*Rushxo[^|]*$']
LOWVAL = re.compile(r'^(rushxo.*|book online|executive cars?|pre-?book.*|24/7.*|fixed[- ]fare private transfer|private transfer|uk|london)$', re.I)
def short_title(t, lim=65):
    t = re.sub(r'\s+', ' ', t).strip().rstrip(' |')
    for rx in [r' Taxi and Private Transfer', r' Taxi & Private Transfer']:
        if len(t) > lim: t = re.sub(rx, ' Taxi', t)
    segs = [x.strip() for x in t.split('|')]
    while len(' | '.join(segs)) > lim and len(segs) > 1:
        lv = [i for i in range(len(segs) - 1, 0, -1) if LOWVAL.match(segs[i])]
        if lv: segs.pop(lv[0]); continue
        np_ = [i for i in range(len(segs) - 1, 0, -1) if '\u00a3' not in segs[i]]
        if np_: segs.pop(np_[0]); continue
        break
    return ' | '.join(segs)
stats = collections.Counter(); samples = collections.defaultdict(list)
def note(k, p, before='', after=''):
    stats[k] += 1
    if len(samples[k]) < 4: samples[k].append((p, before[:80], after[:80]))
HREF = re.compile(r'(href=)(["\'])(?:https?://(?:www\.)?rushxo\.co\.uk)?(/[^"\'#?]*)([^"\']*)\2', re.I)
done_files = 0
for p, r in sorted(P.items()):
    if r['s'] != 200: continue
    f = path_to_file(p)
    if not f: continue
    try: s = open(f, encoding='utf-8', errors='replace').read()
    except OSError: continue
    o = s
    # A links
    if on('links') and redmap:
        def rep(m):
            tgt = redmap.get(m[3])
            if not tgt: return m[0]
            note('links', p, m[3], tgt)
            return '%s%s%s%s' % (m[1], m[2], tgt, '' if '#' in tgt else m[4]) + m[2]
        s = HREF.sub(rep, s)
    head_end = s.find('</head>')
    # I utility noindex
    if on('utility') and UTIL.search(p) and not re.search(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', s, re.I) and head_end > 0:
        s = s[:head_end] + '<meta name="robots" content="noindex,follow">' + s[head_end:]; note('utility', p); head_end = s.find('</head>')
    # B desc trim
    m = re.search(r'(<meta\s+name=["\']description["\']\s+content=["\'])([^"\']*)(["\'])', s, re.I)
    if on('desc') and m and len(html.unescape(m[2])) > 165:
        nd = html.escape(trim_desc(html.unescape(m[2])), quote=False)
        s = s[:m.start(2)] + nd + s[m.end(2):]; note('desc', p, m[2], nd)
        for og in (r'(<meta\s+property=["\']og:description["\']\s+content=["\'])([^"\']*)',):
            mm = re.search(og, s, re.I)
            if mm and len(html.unescape(mm[2])) > 165: s = s[:mm.start(2)] + nd + s[mm.end(2):]
    # D missing desc
    if on('nodesc') and not m and head_end > 0:
        mm = re.search(r'(?is)<main\b.*?</main>', s); body = mm[0] if mm else s
        pp = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'(?is)<p\b[^>]*>(.*?)</p>', body)]
        pp = [x for x in pp if len(x) > 60]
        if pp:
            nd = html.escape(trim_desc(html.unescape(pp[0]), 155), quote=True)
            s = s[:head_end] + '<meta name="description" content="%s">' % nd + s[head_end:]; note('nodesc', p, '', nd); head_end = s.find('</head>')
    # C/H title
    mt = re.search(r'(?is)<title>(.*?)</title>', s)
    if mt:
        t0 = html.unescape(re.sub(r'\s+', ' ', mt[1]).strip()); t = t0
        if on('duptitle') and p in dupset and '-to-' in p:
            orig = pretty(os.path.basename(p)[:-5].split('-to-')[0])
            dest = pretty(os.path.basename(p)[:-5].split('-to-', 1)[1])
            if orig.lower() not in t.lower():
                tail = [x.strip() for x in t.split('|')[1:] if not re.match(r'(?i)rushxo', x.strip())]
                kind = 'Chauffeur Service' if 'chauffeur' in t.lower() else 'Taxi'
                t = ' | '.join(['%s to %s %s' % (orig, dest, kind)] + tail)
        if on('title') and len(t) > 65: t = short_title(t)
        if t != t0:
            s = s[:mt.start(1)] + html.escape(t, quote=False) + s[mt.end(1):]
            note('duptitle' if p in dupset else 'title', p, t0, t)
            mo = re.search(r'(<meta\s+property=["\']og:title["\']\s+content=["\'])([^"\']*)', s, re.I)
            if mo: s = s[:mo.start(2)] + html.escape(t, quote=True) + s[mo.end(2):]
    # E canonical
    mc = re.search(r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']*)["\']', s, re.I)
    head_end = s.find('</head>')
    if on('canon'):
        if not mc and head_end > 0:
            s = s[:head_end] + '<link rel="canonical" href="%s%s">' % (BASE, p) + s[head_end:]; note('canon', p, '', p)
        elif mc:
            tp = U.urlparse(mc[1]).path or '/'
            if (U.urlparse(mc[1]).netloc in ('', 'rushxo.co.uk')) and P.get(tp, {}).get('s') not in (200, None):
                s = s[:mc.start(1)] + BASE + p + s[mc.end(1):]; note('canon', p, mc[1], p)
    # F h1
    if on('h1'):
        nh = len(re.findall(r'<h1\b', s, re.I))
        if nh == 0:
            mm = re.search(r'(?is)<main\b.*?</main>', s)
            if mm:
                seg = mm[0]; seg2 = re.sub(r'(?is)<h2(\b[^>]*)>(.*?)</h2>', r'<h1\1>\2</h1>', seg, count=1)
                if seg2 != seg: s = s.replace(seg, seg2, 1); note('h1', p, 'none', 'h2->h1')
        elif nh > 1:
            cnt = [0]
            def dem(mx):
                cnt[0] += 1
                return mx[0] if cnt[0] == 1 else '<h2' + mx[1] + '>' + mx[2] + '</h2>'
            s = re.sub(r'(?is)<h1(\b[^>]*)>(.*?)</h1>', dem, s); note('h1', p, '%d h1' % nh, 'demoted')
    # G schema
    if on('schema') and 'application/ld+json' not in s and head_end > 0 and p != '/':
        mt2 = re.search(r'(?is)<title>(.*?)</title>', s)
        nm = html.unescape(re.sub(r'\s*\|.*$', '', mt2[1]).strip()) if mt2 else pretty(os.path.basename(p.rstrip('/')).replace('.html', ''))
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": nm, "item": BASE + p}]}
        head_end = s.find('</head>')
        s = s[:head_end] + '<script type="application/ld+json">%s</script>' % json.dumps(ld) + s[head_end:]; note('schema', p)
    if s != o:
        done_files += 1
        if APPLY:
            b = os.path.join(BK, hashlib.md5(f.encode()).hexdigest()[:10] + '-' + os.path.basename(f))
            if not os.path.exists(b): shutil.copy2(f, b)
            open(f, 'w', encoding='utf-8').write(s)
print(('APPLY' if APPLY else 'DRY'), 'files changed:', done_files)
print('redirect targets mapped:', len(redmap))
for k, v in stats.most_common(): print(' %-9s %d' % (k, v))
for k, v in samples.items():
    for x in v: print('  e.g.', k, x[0], '|', x[1], '=>', x[2])
