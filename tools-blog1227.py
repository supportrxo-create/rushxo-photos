#!/usr/bin/env python3
"""blog1227: publish original blog posts (DeepSeek drafts, checked) in each site's own blog layout.
Posts: /root/px/blog1227/<site>-<slug>.json  {slug,title,meta,intro,sections[{h2,paras,bullets}],faqs[[q,a]]}
Each post: the site's newest blog post as the page shell, BlogPosting + FAQPage + BreadcrumbList LD, links only to the site's own route pages and hubs.
Also: adds the post to the site's blog index and sitemap.  Usage: python3 blog1227.py [--site=X] [--apply]
"""
import os, re, sys, json, glob, shutil, html as H, collections
from urllib.parse import urlparse
ARGS = dict(a[2:].split('=', 1) if '=' in a else (a[2:], '1') for a in sys.argv[1:] if a.startswith('--'))
APPLY = 'apply' in ARGS
CFG = {'glt': ('/docker/getlondontransfer/html', 'https://getlondontransfer.co.uk', 'blog/%s.html'),
       'gat': ('/docker/gatwick-airporttaxis/site', 'https://gatwick-airporttaxis.com', 'blog/%s/index.html'),
       'wfc': ('/var/www/woodfordchauffeurcars.co.uk', 'https://www.woodfordchauffeurcars.co.uk', 'blog/%s.html'),
       'ban': ('/docker/banburytaxis/site', 'https://banburytaxis.com', 'blog/%s/index.html'),
       'totg': ('/var/www/taxionthego.co.uk', 'https://taxionthego.co.uk', 'guides/%s/index.html')}   # /blog is 410 on totg (old WordPress), so guides/
BRAND = {'glt': 'Get London Transfer', 'gat': 'Gatwick Airport Taxis', 'wfc': 'Woodford Chauffeur Cars', 'ban': 'Banbury Taxis', 'totg': 'Taxi On The Go'}
LINKS = {
    'european-christmas-markets-weekend-from-london': {'hubs': ['hubs/london-stations/st-pancras-international', 'hubs/london-stations/kings-cross-st-pancras', 'hubs/london-airports/heathrow-airport',
        'hubs/london-airports/gatwick-airport', 'hubs/london-airports/stansted-airport', 'hubs/london-airports/luton-airport', 'hubs/london-airports/london-city-airport', 'hubs/london-airports']},
    'romantic-weekends-from-london-by-car': {'routes': (['central-london', 'westminster', 'mayfair', 'kensington', 'city-of-london'], ['bath', 'brighton', 'oxford', 'rye', 'cotswolds', 'bourton-on-the-water',
        'broadway', 'stow-on-the-wold', 'canterbury', 'whitstable']), 'hubs': ['hubs/cities', 'hubs/london']},
    'family-holiday-gatwick-checklist': {'routes': (['gatwick-airport'], ['central-london', 'brighton', 'croydon', 'crawley', 'victoria', 'reigate', 'horsham', 'guildford', 'redhill', 'east-grinstead']),
        'hubs': ['hubs/london-airports/gatwick-airport', 'hubs']},
    'uk-cruise-ports-compared': {'routes': (['woodford', 'chigwell', 'loughton', 'central-london', 'buckhurst-hill'], ['southampton-cruise-port', 'dover-cruise-port', 'tilbury-cruise-terminal', 'portsmouth-port',
        'harwich-cruise-port']), 'hubs': ['hubs/southampton-cruise', 'hubs/cruise-ports', 'hubs/cruise-ports/dover-cruise-port', 'hubs/cruise-ports/tilbury-cruise-terminal',
        'hubs/cruise-ports/portsmouth-port', 'hubs/cruise-ports/harwich-cruise-port']},
    'oxford-day-trip-from-banbury': {'routes': (['banbury'], ['oxford', 'blenheim-palace', 'bicester-village', 'woodstock', 'bicester', 'oxford-station']), 'hubs': ['counties/oxfordshire', 'hubs/events-outside-london', 'hubs']},
    'christmas-days-out-from-south-east-london': {'routes': (['greenwich', 'bexley', 'bexleyheath', 'bromley', 'lewisham', 'eltham', 'sidcup', 'chislehurst', 'orpington', 'dartford', 'blackheath', 'welling'],
        ['bluewater', 'canterbury', 'rochester', 'hever-castle', 'leeds-castle', 'eltham-palace', 'greenwich', 'chatham', 'sevenoaks']), 'hubs': ['counties/kent', 'hubs/events-outside-london', 'hubs/london']},
}
PL = {}; exec(open('/root/px/places1227.py', encoding='utf-8').read(), PL); info = PL['info']
IDX = json.load(open('/root/px/routeindex.json'))
CANON = {'kingston': 'kingston-upon-thames', 'richmond-upon-thames': 'richmond', 'staines': 'staines-upon-thames', 'london': 'central-london', 'tunbridge-wells': 'royal-tunbridge-wells'}
def sl(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def ekey(s):
    i = info(s)
    return sl(i['name']) if i['type'] in ('airport', 'cruise', 'station', 'venue', 'hotel', 'foreign') else CANON.get(s, s)
e = H.escape
DATE_ISO, DATE_TXT = '2026-12-27', '27 December 2026'
MARK = '<!--blog1227-->'
posts = sorted(glob.glob('/root/px/blog1227/*.json'))
bysite = collections.defaultdict(list)
for p in posts:
    d = json.load(open(p, encoding='utf-8')); bysite[d['site']].append(d)
CSS = ('<style id="bl1227">.bl1227{max-width:820px;margin:0 auto;padding:PADPX 20px 40px;line-height:1.65}.bl1227 .crumb{font-size:.9rem;opacity:.8}.bl1227 .crumb a{text-decoration:none}'
       '.bl1227 .meta{opacity:.75;font-size:.92rem;margin:4px 0 16px}.bl1227 .lead{font-size:1.08rem}.bl1227 h2{margin:30px 0 10px}.bl1227 h3{margin:16px 0 6px;font-size:1.05rem}'
       '.bl1227 ul{padding-left:22px}.bl1227 .cta{display:inline-block;margin:10px 0;padding:12px 20px;border-radius:8px;background:#111;color:#fff;text-decoration:none;font-weight:700}</style>')
for site, plist in bysite.items():
    if ARGS.get('site') and ARGS['site'] != site: continue
    ROOT, DOM, PAT = CFG[site]; BAK = '/root/px/blog1227/bak/' + site; os.makedirs(BAK, exist_ok=True)
    BD = PAT.split('/')[0]; BLAB = 'Blog' if BD == 'blog' else 'Guides'
    bdir = os.path.join(ROOT, BD)
    if site == 'totg' and APPLY:   # undo the first run under /blog/ (410 there)
        for f in glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html')) + [os.path.join(ROOT, 'blog', 'index.html')]:
            if os.path.exists(f) and MARK in open(f, encoding='utf-8', errors='replace').read():
                os.remove(f)
                try: os.rmdir(os.path.dirname(f))
                except OSError: pass
        try: os.rmdir(os.path.join(ROOT, 'blog'))
        except OSError: pass
        smx = os.path.join(ROOT, 'sitemap.xml')
        if os.path.exists(smx):
            x = open(smx, encoding='utf-8').read(); y = re.sub(r'<url><loc>https://taxionthego\.co\.uk/blog/[^<]*</loc>(?:<lastmod>[^<]*</lastmod>)?</url>\n', '', x)
            if y != x: open(smx, 'w', encoding='utf-8').write(y); print('totg: removed /blog/ sitemap lines')
    shells = [p for p in glob.glob(bdir + '/*.html') + glob.glob(bdir + '/*/index.html') if not p.endswith('blog/index.html') and '.bak' not in p and MARK not in open(p, encoding='utf-8', errors='replace').read()]
    shells.sort(key=os.path.getmtime)
    if shells: SHELL = open(shells[-1], encoding='utf-8', errors='replace').read()
    else: SHELL = open(os.path.join(ROOT, 'boroughs/enfield/index.html'), encoding='utf-8', errors='replace').read()
    mc = re.search(r'rel="canonical"\s+href="([^"]+)"', SHELL)
    style = 'html' if ((mc and mc.group(1).endswith('.html')) or site == 'glt') else 'bare'   # glt 301s bare -> .html
    def purl(slug):
        rel = PAT % slug
        if rel.endswith('/index.html'): return DOM + '/' + rel[:-10]
        return DOM + '/' + (rel if style == 'html' else rel[:-5])
    bk = collections.Counter(h for h in re.findall(r'href="([^"#?]*book[^"]*)"', SHELL, re.I) if not h.startswith('http') or urlparse(h).netloc in urlparse(DOM).netloc)
    BOOK = bk.most_common(1)[0][0] if bk else '/'
    rows = IDX[site]
    def links_for(slug):
        spec = LINKS.get(slug, {}); out = []
        for h in spec.get('hubs', []):
            if os.path.exists(os.path.join(ROOT, h, 'index.html')):
                t = h.split('/')[-1].replace('-', ' ').title() if '/' in h else 'All route hubs'
                lab = {'hubs': 'All route hubs', 'hubs/cities': 'Towns and cities we cover', 'hubs/london': 'London areas we cover', 'hubs/cruise-ports': 'All cruise and ferry ports',
                       'hubs/southampton-cruise': 'Southampton cruise transfers', 'hubs/london-airports': 'All London airport transfers', 'hubs/events-outside-london': 'Events and days out outside London'}.get(h)
                if not lab:
                    if h.startswith('counties/'): lab = 'Taxis in ' + t
                    elif 'airports/' in h: lab = t.replace('Airport', 'Airport') + ' transfers'
                    elif 'stations/' in h: lab = t.replace('St Pancras International', "St Pancras International") + ' station transfers'
                    elif 'cruise-ports/' in h: lab = t + ' transfers'
                    else: lab = t
                out.append(('/' + h + '/', lab))
        if 'routes' in spec:
            A, B = set(spec['routes'][0]), set(spec['routes'][1]); seen = set(); n = 0
            for r in rows:
                ka, kb = ekey(r['os']), ekey(r['ds'])
                if (ka in A and kb in B) or (kb in A and ka in B):
                    anchor = '%s to %s' % (info(r['os'])['name'], info(r['ds'])['name'])
                    if anchor in seen: continue
                    seen.add(anchor); n += 1
                    out.append(('/' + (r['rel'][:-10] if r['rel'].endswith('index.html') else r['rel']), anchor + ' taxi'))
                    if n >= 10: break
        return out
    made = []
    for d in plist:
        slug = d['slug']; url = purl(slug); path = urlparse(url).path
        words = len(' '.join([d['intro']] + [p for s in d['sections'] for p in s['paras']]).split()); mins = max(3, round(words / 200))
        body = '<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; <a href="/%s/">%s</a> &rsaquo; %s</nav>' % (BD, BLAB, e(d['title']))
        body += '<h1>%s</h1><p class="meta"><time datetime="%s">%s</time> &middot; %d min read &middot; %s</p><p class="lead">%s</p>' % (e(d['title']), DATE_ISO, DATE_TXT, mins, e(BRAND[site]), e(d['intro']))
        for s in d['sections']:
            body += '<h2>%s</h2>%s' % (e(s['h2']), ''.join('<p>%s</p>' % e(p) for p in s['paras']))
            if s.get('bullets'): body += '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(b) for b in s['bullets'])
        lk = links_for(slug)
        if lk: body += '<h2>Plan your journey</h2><ul>%s</ul>' % ''.join('<li><a href="%s">%s</a></li>' % (e(u), e(t)) for u, t in lk)
        body += '<p><a class="cta" href="%s">Get a fixed fare and book</a></p>' % e(BOOK)
        body += '<h2>Frequently asked questions</h2>%s' % ''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in d['faqs'])
        if re.search(r'£|(?:\+44|\b0\d{3,4})[\s\d]{6,}', body): print('UNSAFE', site, slug); continue
        t = SHELL
        t = re.sub(r'<title>.*?</title>', '<title>%s | %s</title>' % (e(d['title']), e(BRAND[site])), t, count=1, flags=re.S)
        for rx in (r'<meta[^>]+name="description"[^>]*>', r'<link[^>]+rel="canonical"[^>]*>', r'<link[^>]+hreflang=[^>]*>', r'<meta[^>]+name="robots"[^>]*>',
                   r'<meta[^>]+property="og:(?:title|description|url|type|image)"[^>]*>', r'<meta[^>]+name="twitter:(?:title|description|image)"[^>]*>', r'<meta[^>]+property="article:[^"]*"[^>]*>'):
            t = re.sub(rx, '', t, flags=re.I)
        t = re.sub(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', '', t, flags=re.S | re.I)
        ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": d['title'], "description": d['meta'], "datePublished": DATE_ISO, "dateModified": DATE_ISO,
               "author": {"@type": "Organization", "name": BRAND[site], "url": DOM + '/'}, "publisher": {"@type": "Organization", "name": BRAND[site], "url": DOM + '/'},
               "mainEntityOfPage": url, "wordCount": words},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOM + '/'},
               {"@type": "ListItem", "position": 2, "name": BLAB, "item": DOM + '/' + BD + '/'}, {"@type": "ListItem", "position": 3, "name": d['title'], "item": url}]},
              {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d['faqs']]}]
        head = ('<meta name="description" content="%s"><link rel="canonical" href="%s"><meta name="robots" content="index,follow"><meta property="og:type" content="article">'
                '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="article:published_time" content="%s">%s%s') % (
            e(d['meta']), url, e(d['title']), e(d['meta']), url, DATE_ISO, ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld),
            CSS.replace('PADPX', '22px'))
        t = t.replace('</head>', head + '</head>', 1)
        mpos = t.find('<main')
        if mpos > 0:   # the template post's own breadcrumb/title in the header hero, before <main>
            pre = re.sub(r'(<nav[^>]*>(?:(?!</nav>).)*?<a href="/' + BD + r'/">[^<]*</a>\s*(?:/|&rsaquo;|&gt;|›)\s*)[^<]+(</nav>)', lambda m: m.group(1) + e(d['title']) + m.group(2), t[:mpos], flags=re.S)
            t = pre + t[mpos:]
        inner = MARK + '<article class="bl1227 blog-article">%s</article>' % body
        m = re.search(r'<main[^>]*>', t)
        if m:
            end = t.find('</main>', m.end())
            if end < 0: end = t.find('<footer', m.end())
            t = t[:m.end()] + inner + t[end:]
        else:
            f = t.find('<footer'); t = t[:f] + '<main>' + inner + '</main>' + t[f:]
        fp = os.path.join(ROOT, PAT % slug)
        if os.path.exists(fp) and MARK not in open(fp, encoding='utf-8', errors='replace').read(): print('EXISTS-NOT-OURS', fp); continue
        made.append((d, url, path)); print(site, 'post', url, 'words', words, 'links', len(lk), 'book', BOOK)
        if APPLY: os.makedirs(os.path.dirname(fp), exist_ok=True); open(fp, 'w', encoding='utf-8').write(t)
    # ---- blog index ----
    ix = os.path.join(bdir, 'index.html')
    if os.path.exists(ix) and MARK not in open(ix, encoding='utf-8', errors='replace').read():
        s = open(ix, encoding='utf-8', errors='replace').read(); orig = s
        m0 = re.search(r'href="(?:https?://[^"/]+)?/' + BD + r'/(?!index)([^"#]+)"', s)
        hrefs = re.findall(r'href="(?:https?://[^"/]+)?/' + BD + r'/(?!index)([^"#]+)"', s); ex_html = sum(h.endswith('.html') for h in hrefs) * 2 > len(hrefs)
        for d, url, path in reversed(made):
            href = path if (path.endswith('/') or ex_html or not path.endswith('.html')) else path[:-5]
            if not ex_html and href.endswith('.html'): href = href[:-5]
            if href.endswith('.html') and 'href="%s"' % href[:-5] in s: s = s.replace('href="%s"' % href[:-5], 'href="%s"' % href)
            if 'href="%s"' % href in s: continue
            if site == 'glt':
                a = s.find('<article class="blog-article">'); u = re.compile(r'<ul[^>]*>').search(s, a if a >= 0 else 0)
                if u: s = s[:u.end()] + '<li><a href="%s">%s</a></li>' % (e(href), e(d['title'])) + s[u.end():]
            elif site == 'gat':
                a = s.find('<h1'); u = re.compile(r'<ul[^>]*>').search(s, a if a >= 0 else 0)
                if u: s = s[:u.end()] + '<li><a href="%s">%s</a>: %s</li>' % (e(href), e(d['title']), e(d['meta'])) + s[u.end():]
            elif site == 'wfc':
                a = s.find('Latest guides'); u = re.compile(r'<ul class="related"[^>]*>').search(s, a if a >= 0 else 0)
                if u: s = s[:u.end()] + '<li><a href="%s"><strong>%s</strong></a><br><span class="small">%s</span></li>' % (e(href), e(d['title']), e(d['meta'])) + s[u.end():]
            elif site == 'ban':
                a = s.find('<article class="post-card')
                if a >= 0:
                    b = s.find('</article>', a) + len('</article>'); card = s[a:b]
                    card = re.sub(r'<svg.*?</svg>', '', card, flags=re.S)
                    card = re.sub(r'href="[^"]*"', 'href="%s"' % e(href), card)
                    card = re.sub(r'(<h3[^>]*>\s*<a[^>]*>).*?(</a>)', lambda m: m.group(1) + e(d['title']) + m.group(2), card, count=1, flags=re.S)
                    card = re.sub(r'<p>.*?</p>', '<p>%s</p>' % e(d['meta']), card, count=1, flags=re.S)
                    card = re.sub(r'(<span class="tag">).*?(</span>)', r'\1Travel guides\2', card, count=1, flags=re.S)
                    card = re.sub(r'\d{1,2} [A-Z][a-z]+ 20\d\d', DATE_TXT, card, count=1)
                    card = re.sub(r'\d+ min read', '%d min read' % max(3, round(len(json.dumps(d).split()) / 230)), card, count=1)
                    s = s[:a] + card + s[a:]
            if APPLY and s != orig:
                if not os.path.exists(os.path.join(BAK, 'index.html.bak')): shutil.copy2(ix, os.path.join(BAK, 'index.html.bak'))
        if s != orig:
            print(site, 'index updated (+%d chars)' % (len(s) - len(orig)))
            if APPLY: open(ix, 'w', encoding='utf-8').write(s)
    elif made:
        # site with no blog index (totg): our own index page from the shell
        lst = ''.join('<li><a href="%s"><strong>%s</strong></a><br>%s</li>' % (e(p), e(d['title']), e(d['meta'])) for d, u, p in made)
        t = SHELL
        t = re.sub(r'<title>.*?</title>', '<title>Travel guides and days out | %s</title>' % e(BRAND[site]), t, count=1, flags=re.S)
        for rx in (r'<meta[^>]+name="description"[^>]*>', r'<link[^>]+rel="canonical"[^>]*>', r'<meta[^>]+name="robots"[^>]*>', r'<meta[^>]+property="og:(?:title|description|url)"[^>]*>'):
            t = re.sub(rx, '', t, flags=re.I)
        t = re.sub(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', '', t, flags=re.S | re.I)
        t = t.replace('</head>', '<meta name="description" content="Travel guides and days out from %s: airports, Kent, Surrey and Sussex, by pre-booked car."><link rel="canonical" href="%s/guides/"><meta name="robots" content="index,follow">%s</head>' % (
            'South East London', DOM, CSS.replace('PADPX', '22px')), 1)
        inner = MARK + '<article class="bl1227"><nav class="crumb"><a href="/">Home</a> &rsaquo; Guides</nav><h1>Travel guides and days out</h1><ul>%s</ul></article>' % lst
        m = re.search(r'<main[^>]*>', t); end = t.find('</main>', m.end()); t = t[:m.end()] + inner + t[end:]
        print(site, 'new blog index')
        if APPLY: os.makedirs(bdir, exist_ok=True); open(ix, 'w', encoding='utf-8').write(t)
    # ---- sitemap ----
    if APPLY and made:
        smi = os.path.join(ROOT, 'sitemap.xml'); urls = [u for d, u, p in made] + ([DOM + '/guides/'] if site == 'totg' else [])
        if os.path.exists(smi):
            s = open(smi, encoding='utf-8').read()
            if not os.path.exists(os.path.join(BAK, 'sitemap.xml.bak')): shutil.copy2(smi, os.path.join(BAK, 'sitemap.xml.bak'))
            if '<sitemapindex' in s:
                sm2 = os.path.join(ROOT, 'sitemap-blog1227.xml')
                open(sm2, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, DATE_ISO) for u in urls))
                if 'sitemap-blog1227.xml' not in s: s = s.replace('</sitemapindex>', '<sitemap><loc>%s/sitemap-blog1227.xml</loc></sitemap>\n</sitemapindex>' % DOM)
            else:
                for u in urls:
                    if u.endswith('.html'): s = s.replace('<loc>%s</loc>' % u[:-5], '<loc>%s</loc>' % u)
                have = set(re.findall(r'<loc>([^<]+)</loc>', s))
                s = s.replace('</urlset>', ''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (u, DATE_ISO) for u in urls if u not in have) + '</urlset>')
            open(smi, 'w', encoding='utf-8').write(s)
print('blog1227', 'APPLIED' if APPLY else 'DRY')
