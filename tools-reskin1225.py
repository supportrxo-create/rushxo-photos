#!/usr/bin/env python3
"""Re-skin new route pages to match each site's best native page, dedupe, interlink.

Phases per site:
 1. DEDUPE: normalise route keys (alias map, -taxi/-transfer stripped); where a new
    generated page duplicates an older native page, the new one becomes a redirect
    stub (canonical + meta refresh) and leaves the sitemap.
 2. RESKIN: shell = exemplar head (to its <h1) + exemplar tail (its footer/mobile
    bar/scripts to </html>). Each generated page is rebuilt as shell + own content,
    with title/meta/canonical/og/FAQ JSON-LD carried over.
 3. INTERLINK: reverse-route link on every page, hub mesh on taxis-from-* hubs,
    master-hub link from an indexed page on lt247/ltt/gat.

Dry run by default; --apply writes. Backups only for pre-existing files it edits
(linkfrom pages) under /root/px/reskin1225/; generated pages are rebuilt in place
(their originals are already in /root/px/enrich1225 backups).
"""
import sys, os, re, glob, shutil, html as H

APPLY = '--apply' in sys.argv
ONLY = None
for a in sys.argv[1:]:
    if a.startswith('--site='): ONLY = a.split('=',1)[1]
BAK = '/root/px/reskin1225'
RSK = '<!--reskin1225-->'
DUP = '<!--dupe1225-->'

SITES = {
 'glt': dict(root='/docker/getlondontransfer/html', flat=True,
   base='https://getlondontransfer.co.uk',
   exemplar='/docker/getlondontransfer/html/poplar-to-heathrow-taxi.html',
   master='/richmond-area-taxi.html', master2='/london-borough-taxi-routes.html',
   linkfrom=None, accent='#d4a259'),
 'hlt': dict(root='/docker/heathrowlicensedtaxis/html', flat=False,
   base='https://heathrowlicensedtaxis.co.uk',
   exemplar='/docker/heathrowlicensedtaxis/html/heathrow-taxi-prices/index.html',
   master='/richmond-area-taxis/', master2=None,
   linkfrom=None, accent='#e0b15c'),
 'lt247': dict(root='/docker/lutontaxi247/html', flat=False,
   base='https://lutontaxi247.com',
   exemplar='/docker/lutontaxi247/html/24-hour-taxi-luton/index.html',
   master='/luton-area-taxis/', master2=None,
   linkfrom='/docker/lutontaxi247/html/airport-taxis/index.html', accent='#f0c040'),
 'ltt': dict(root='/docker/lutontaxitransfers/html', flat=False,
   base='https://lutontaxitransfers.co.uk',
   exemplar='/docker/lutontaxitransfers/html/airports/index.html',
   master='/luton-area-taxis/', master2=None,
   linkfrom='/docker/lutontaxitransfers/html/areas/index.html', accent='#e8b830'),
 'gat': dict(root='/docker/gatwick-airporttaxis/site', flat=False,
   base='https://gatwick-airporttaxis.com',
   exemplar_candidates=['/docker/gatwick-airporttaxis/site/bromley-to-gatwick/index.html',
                        '/docker/gatwick-airporttaxis/site/fleet.html',
                        '/docker/gatwick-airporttaxis/site/index.html'],
   master='/gatwick-area-taxis/', master2=None,
   linkfrom='/docker/gatwick-airporttaxis/site/index.html', accent='#4da6ff'),
}

ALIAS = {'heathrow-airport':'heathrow','gatwick-airport':'gatwick','stansted-airport':'stansted',
         'london-city-airport':'london-city','southend-airport':'southend','the-o2-arena':'o2',
         'o2-arena':'o2','wimbledon-tennis':'wimbledon-aeltc','kings-cross-station':'kings-cross',
         'st-pancras-international':'st-pancras','paddington-station':'paddington',
         'waterloo-station':'waterloo','victoria-station':'victoria','euston-station':'euston',
         'liverpool-street-station':'liverpool-street','clapham-junction-station':'clapham-junction'}

GEN_SIG = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport"'

def norm(slug):
    s = re.sub(r'-(taxi|transfer|transfers|cab|minicab)$', '', slug)
    return ALIAS.get(s, s)

def route_files(S):
    r = S['root']
    if S['flat']:
        return [f for f in glob.glob(r + '/*-to-*.html')]
    return [f for f in glob.glob(r + '/*-to-*/index.html')]

def slug_of(S, f):
    return (os.path.basename(f)[:-5] if S['flat'] else os.path.basename(os.path.dirname(f)))

def url_of(S, slug):
    return ('/%s.html' % slug) if S['flat'] else ('/%s/' % slug)

def is_generated(txt):
    return txt.startswith(GEN_SIG) and 'class="wrap"' in txt

def rx(p, txt, g=1):
    m = re.search(p, txt, re.S)
    return m.group(g) if m else ''

def split_shell(ex):
    """Return (head_shell, tail_shell) from exemplar HTML."""
    i = ex.find('<h1')
    if i < 0: return None, None
    head = ex[:i]
    tail_pos = -1
    for pat in ['<footer', '<div class="max-clicks-cta', '<div class="glt-mobile-cta',
                '<div class="mbar', '<div class="bk1224', '<nav class="bottom']:
        j = ex.rfind(pat)
        if j > i and (tail_pos < 0 or j < tail_pos):
            tail_pos = j
    if tail_pos < 0:
        j = ex.rfind('</body>')
        tail_pos = j if j > i else len(ex)
    tail = ex[tail_pos:]
    if '</body>' not in tail: tail += '</body></html>'
    return head, tail

def swap_head(head, title, desc, canon, jsonld):
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head, count=1, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\g<1>' + desc.replace('\\','') + r'\g<2>', h, count=1)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\g<1>' + canon + r'\g<2>', h, count=1)
    if '<link rel="canonical"' not in h:
        h = h.replace('</head>', '<link rel="canonical" href="%s"></head>' % canon, 1)
    for prop in ['og:title','twitter:title']:
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % prop, r'\g<1>' + title + r'\g<2>', h, count=1)
    for prop in ['og:description','twitter:description']:
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % prop, r'\g<1>' + desc + r'\g<2>', h, count=1)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r'\g<1>' + canon + r'\g<2>', h, count=1)
    # drop exemplar page-specific structured data, keep org/site-wide kinds
    def drop(m):
        return '' if ('FAQPage' in m.group(0) or 'BreadcrumbList' in m.group(0)) else m.group(0)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', drop, h, flags=re.S)
    if jsonld:
        h = h.replace('</head>', '<script type="application/ld+json">%s</script></head>' % jsonld, 1)
    return h

def content_of(gen, S, rev_link):
    """Extract our content from a generated page and restyle for embedding."""
    style = rx(r'<style>(.*?)</style>', gen)
    # remove rules that fight the host theme
    style = re.sub(r'(?:^|})\s*(?:body|header(?:\s+a)?)\s*{[^}]*}', '}', style)
    style = style.strip('}').strip()
    style = '.rx1226{line-height:1.55}.rx1226 ' + style.replace('}', '}.rx1226 ').rstrip('.rx1226 ') if style else ''
    i = gen.find('<div class="wrap">')
    j = gen.rfind('</body>')
    if i < 0 or j < 0: return None
    inner = gen[i:j]
    out = '<style>%s</style><div class="rx1226" style="max-width:960px;margin:0 auto;padding:0 1rem">%s%s</div>' % (style, inner, rev_link)
    return out

def main():
    for site, S in SITES.items():
        if ONLY and site != ONLY: continue
        # exemplar
        ex_path = S.get('exemplar')
        if not ex_path:
            for c in S.get('exemplar_candidates', []):
                if os.path.exists(c): ex_path = c; break
        if not ex_path or not os.path.exists(ex_path):
            print(site, 'NO EXEMPLAR'); continue
        ex = open(ex_path, encoding='utf-8', errors='replace').read()
        head_sh, tail_sh = split_shell(ex)
        if not head_sh:
            print(site, 'SHELL SPLIT FAILED'); continue

        files = route_files(S)
        info = {}
        for f in files:
            try: txt = open(f, encoding='utf-8', errors='replace').read()
            except Exception: continue
            sl = slug_of(S, f)
            m = re.match(r'(.+?)-to-(.+)$', sl)
            if not m: continue
            a = m.group(1); b = m.group(2)
            info[f] = dict(slug=sl, a=a, b=norm(b) and b, key=(norm(a), norm(b)), txt=txt,
                           gen=is_generated(txt), size=len(txt))

        # 1 DEDUPE
        bykey = {}
        for f, d in info.items(): bykey.setdefault(d['key'], []).append(f)
        dupes = 0
        smap_path = S['root'] + '/sitemap.xml'
        smap = open(smap_path, encoding='utf-8', errors='replace').read() if os.path.exists(smap_path) else ''
        for key, fl in bykey.items():
            if len(fl) < 2: continue
            keep = sorted(fl, key=lambda f: (info[f]['gen'], -info[f]['size']))[0]
            for f in fl:
                if f == keep: continue
                d = info[f]
                if not d['gen']: continue  # never touch two old pages
                if DUP in d['txt'] or RSK in d['txt']: continue
                target = url_of(S, info[keep]['slug'])
                stub = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">%s'
                        '<title>Redirecting…</title><link rel="canonical" href="%s">'
                        '<meta http-equiv="refresh" content="0;url=%s"><meta name="robots" content="noindex">'
                        '</head><body><p><a href="%s">Continue to the fare page</a></p></body></html>'
                        % (DUP, S['base'] + target, target, target))
                if APPLY: open(f, 'w', encoding='utf-8').write(stub)
                u = S['base'] + url_of(S, d['slug'])
                if smap and u in smap:
                    smap = smap.replace('<url><loc>%s</loc></url>\n' % u, '')
                d['txt'] = stub; d['gen'] = False
                dupes += 1
        if APPLY and smap:
            open(smap_path, 'w', encoding='utf-8').write(smap)

        # 2+3 RESKIN with reverse link
        slug_set = {d['slug'] for d in info.values()}
        res = 0; skipped = 0
        for f, d in info.items():
            if not d['gen']: continue
            if RSK in d['txt']: skipped += 1; continue
            gen = d['txt']
            title = rx(r'<title>(.*?)</title>', gen) or d['slug']
            desc = rx(r'<meta name="description" content="([^"]*)"', gen)
            canon = rx(r'<link rel="canonical" href="([^"]*)"', gen) or (S['base'] + url_of(S, d['slug']))
            jsonld = rx(r'<script type="application/ld\+json">(.*?)</script>', gen)
            # reverse link
            m = re.match(r'(.+?)-to-(.+?)(-taxi|-transfer)?$', d['slug'])
            rev_link = ''
            if m:
                suf = m.group(3) or ''
                for cand in [m.group(2)+'-to-'+m.group(1)+suf,
                             m.group(2)+'-to-'+m.group(1)+'-taxi',
                             m.group(2)+'-to-'+m.group(1)+'-transfer',
                             m.group(2)+'-to-'+m.group(1)]:
                    if cand in slug_set and cand != d['slug']:
                        pa = m.group(1).replace('-',' ').title(); pb = m.group(2).replace('-',' ').title()
                        rev_link = ('<p style="margin:1.2rem 0"><a href="%s" style="color:%s;font-weight:700">'
                                    '\u21c4 Travelling the other way? %s to %s fares &rarr;</a></p>'
                                    % (url_of(S, cand), S['accent'], H.escape(pb), H.escape(pa)))
                        break
            body = content_of(gen, S, rev_link)
            if body is None: skipped += 1; continue
            page = swap_head(head_sh, title, desc, canon, jsonld) + RSK + body + tail_sh
            if APPLY: open(f, 'w', encoding='utf-8').write(page)
            res += 1

        # 3b hub mesh + linkfrom
        hubs = sorted(glob.glob(S['root'] + ('/taxis-from-*.html' if S['flat'] else '/taxis-from-*/index.html')))
        meshed = 0
        for hp in hubs:
            t = open(hp, encoding='utf-8', errors='replace').read()
            if 'hubmesh1226' in t or '</body>' not in t: continue
            me = slug_of(S, hp) if not S['flat'] else os.path.basename(hp)[:-5]
            others = []
            for o in hubs:
                osl = slug_of(S, o) if not S['flat'] else os.path.basename(o)[:-5]
                if osl != me: others.append(osl)
            import hashlib
            hh = int(hashlib.md5(me.encode()).hexdigest(), 16)
            pick = [others[(hh + k*7) % len(others)] for k in range(min(10, len(others)))] if others else []
            seen = []
            links = ''
            for p in pick:
                if p in seen: continue
                seen.append(p)
                nm = p.replace('taxis-from-','').replace('-',' ').title()
                links += '<a href="%s" style="display:inline-block;margin:.2rem .5rem;color:%s">%s</a>' % (url_of(S, p), S['accent'], H.escape('Taxis from ' + nm))
            block = ('<!--hubmesh1226--><section style="max-width:960px;margin:1rem auto;padding:0 1rem">'
                     '<h2 style="font-size:1.02rem;color:%s">Nearby pick-up areas</h2><p>%s</p>'
                     '<p><a href="%s" style="color:%s;font-weight:700">All routes &rarr;</a>%s</p></section>'
                     % (S['accent'], links, S['master'], S['accent'],
                        (' &middot; <a href="%s" style="color:%s;font-weight:700">Borough routes &rarr;</a>' % (S['master2'], S['accent'])) if S.get('master2') else ''))
            t = t.replace('</body>', block + '</body>', 1)
            if APPLY: open(hp, 'w', encoding='utf-8').write(t)
            meshed += 1

        lf = S.get('linkfrom')
        linked = 0
        if lf and os.path.exists(lf):
            t = open(lf, encoding='utf-8', errors='replace').read()
            if S['master'] not in t and '</body>' in t:
                if APPLY:
                    os.makedirs(BAK, exist_ok=True)
                    bp = os.path.join(BAK, site + '-linkfrom.bak')
                    if not os.path.exists(bp): shutil.copy2(lf, bp)
                t = t.replace('</body>', '<p style="max-width:900px;margin:1.2rem auto;text-align:center"><a href="%s" style="color:%s;font-weight:700">All local area taxi routes \u2192</a></p></body>' % (S['master'], S['accent']), 1)
                if APPLY: open(lf, 'w', encoding='utf-8').write(t)
                linked = 1

        print('%s: routes=%d dupes_stubbed=%d reskinned=%d skipped=%d hubs_meshed=%d linkfrom=%d'
              % (site, len(info), dupes, res, skipped, meshed, linked))
    print('RESKIN1225', 'APPLIED' if APPLY else 'DRY')

main()
