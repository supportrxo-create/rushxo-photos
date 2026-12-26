#!/usr/bin/env python3
"""Reskin HUB pages (taxis-from-*, area masters) to each site's native shell —
same exemplar head/tail technique as reskin1225, which the route pages got but
hubs did not. Injects DeepSeek per-town hub intro + pickup tip from
/root/px/hub-content.json where available. Adds rxfix contrast CSS on light
sites. Also phase IMG: sitewide responsive-image rule on every html file of
all sites (img max-width:100%; height:auto).

Dry run by default; --apply writes. Backups of each hub page it rewrites go to
/root/px/hubskin1226/<site>/.
"""
import sys, os, re, glob, json, shutil, html as H

APPLY = '--apply' in sys.argv
BAK = '/root/px/hubskin1226'
RSK = '<!--reskin1225--><!--hubskin1226-->'
GEN_SIG = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport"'

SITES = {
 'glt': dict(root='/docker/getlondontransfer/html', flat=True,
   base='https://getlondontransfer.co.uk',
   exemplar='/docker/getlondontransfer/html/poplar-to-heathrow-taxi.html',
   masters=['richmond-area-taxi.html','london-borough-taxi-routes.html'],
   light=False, accent='#d4a259'),
 'hlt': dict(root='/docker/heathrowlicensedtaxis/html', flat=False,
   base='https://heathrowlicensedtaxis.co.uk',
   exemplar='/docker/heathrowlicensedtaxis/html/heathrow-taxi-prices/index.html',
   masters=['richmond-area-taxis/index.html'],
   light=False, accent='#e0b15c'),
 'lt247': dict(root='/docker/lutontaxi247/html', flat=False,
   base='https://lutontaxi247.com',
   exemplar='/docker/lutontaxi247/html/24-hour-taxi-luton/index.html',
   masters=['luton-area-taxis/index.html'],
   light=True, accent='#0f7a40'),
 'ltt': dict(root='/docker/lutontaxitransfers/html', flat=False,
   base='https://lutontaxitransfers.co.uk',
   exemplar='/docker/lutontaxitransfers/html/airports/index.html',
   masters=['luton-area-taxis/index.html'],
   light=True, accent='#0b4fa8'),
 'gat': dict(root='/docker/gatwick-airporttaxis/site', flat=False,
   base='https://gatwick-airporttaxis.com',
   exemplar_candidates=['/docker/gatwick-airporttaxis/site/bromley-to-gatwick/index.html',
                        '/docker/gatwick-airporttaxis/site/fleet.html',
                        '/docker/gatwick-airporttaxis/site/index.html'],
   masters=['gatwick-area-taxis/index.html'],
   light=True, accent='#b7791f'),
}

MASTER_TOWN = {'richmond-area-taxi':'richmond','richmond-area-taxis':'richmond',
               'luton-area-taxis':'luton','gatwick-area-taxis':'crawley',
               'london-borough-taxi-routes':'westminster'}

RXFIX = '''<style id="rxfix1226">
.rx1226{color:#334155}
.rx1226 h1,.rx1226 h2,.rx1226 h3,.rx1226 h4,.rx1226 strong,.rx1226 b,.rx1226 summary{color:#101828}
.rx1226 p,.rx1226 li,.rx1226 td,.rx1226 th{color:#334155}
.rx1226 .meta{color:#475569}
.rx1226 .sm,.rx1226 .sm a{color:ACCENT}
.rx1226 .chips span{color:#1f2937;border:1px solid #cbd5e1;background:#fff}
.rx1226 .card{background:#fff;border:1px solid #e2e8f0}
.rx1226 .card *{color:#334155}
.rx1226 .card h3,.rx1226 .card strong,.rx1226 .card b{color:#101828}
.rx1226 a:not(.cta):not(.b2){color:ACCENT}
.rx1226 .b2{color:#1f2937;border-color:#64748b}
.rx1226 details{color:#334155;border-color:#e2e8f0}
.rx1226 .rel,.rx1226 .rel a{color:ACCENT}
</style>'''

def rx(p, txt, g=1):
    m = re.search(p, txt, re.S)
    return m.group(g) if m else ''

def is_generated(txt):
    return txt.startswith(GEN_SIG) and 'class="wrap"' in txt

def split_shell(ex):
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
    def drop(m):
        return '' if ('FAQPage' in m.group(0) or 'BreadcrumbList' in m.group(0)) else m.group(0)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', drop, h, flags=re.S)
    if jsonld:
        h = h.replace('</head>', '<script type="application/ld+json">%s</script></head>' % jsonld, 1)
    return h

def fix_crumb(head, label):
    """Replace the last breadcrumb label before content with the page's own label (glt/hlt heads carry exemplar crumbs)."""
    m = None
    for mm in re.finditer(r'<nav[^>]*>.*?</nav>', head, re.S):
        if '>Home<' in mm.group(0) or 'readcrumb' in mm.group(0).lower():
            m = mm
    if not m: return head
    nav = m.group(0)
    segs = list(re.finditer(r'>([^<>]*[A-Za-z][^<>]*)<', nav))
    if not segs: return head
    last = segs[-1]
    L = last.group(1)
    pm = re.match(r'^([^A-Za-z]*)', L)
    newL = (pm.group(1) if pm else '') + H.escape(label)
    nav2 = nav[:last.start(1)] + newL + nav[last.end(1):]
    return head[:m.start()] + nav2 + head[m.end():]

def content_of(gen, intro_html):
    style = rx(r'<style>(.*?)</style>', gen)
    style = re.sub(r'(?:^|})\s*(?:body|header(?:\s+a)?)\s*{[^}]*}', '}', style)
    style = style.strip('}').strip()
    style = '.rx1226{line-height:1.55}.rx1226 ' + style.replace('}', '}.rx1226 ').rstrip('.rx1226 ') if style else ''
    i = gen.find('<div class="wrap">')
    j = gen.rfind('</body>')
    if i < 0 or j < 0: return None
    inner = gen[i:j]
    if intro_html:
        k = inner.find('</h1>')
        if k >= 0:
            inner = inner[:k+5] + intro_html + inner[k+5:]
        else:
            inner = intro_html + inner
    return '<style>%s</style><div class="rx1226" style="max-width:960px;margin:0 auto;padding:0 1rem">%s</div>' % (style, inner)

def hub_files(S):
    r = S['root']
    out = sorted(glob.glob(r + ('/taxis-from-*.html' if S['flat'] else '/taxis-from-*/index.html')))
    for mrel in S['masters']:
        p = os.path.join(r, mrel)
        if os.path.exists(p): out.append(p)
    return out

def hub_slug(S, f):
    b = os.path.basename(f)
    if b == 'index.html':
        return os.path.basename(os.path.dirname(f))
    return b[:-5]

def url_of(S, slug):
    return ('/%s.html' % slug) if S['flat'] else ('/%s/' % slug)

def main():
    hubjson = {}
    hp = '/root/px/hub-content.json'
    if os.path.exists(hp):
        hubjson = json.load(open(hp, encoding='utf-8'))
    print('hub content towns:', len(hubjson))

    for site, S in SITES.items():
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
        if site == 'hlt':
            head_sh = re.sub(r'>(\s*)Guide(\s*[\u00b7\u2022|-]\s*)Updated[^<]*<',
                             r'>\1Route guide\2Fixed fares, 24/7<', head_sh, count=1, flags=re.I)
            tail_sh2 = tail_sh
        done = skipped = notgen = 0
        for f in hub_files(S):
            try: txt = open(f, encoding='utf-8', errors='replace').read()
            except Exception: continue
            if 'hubskin1226' in txt: skipped += 1; continue
            if not is_generated(txt): notgen += 1; continue
            slug = hub_slug(S, f)
            town = slug.replace('taxis-from-', '') if slug.startswith('taxis-from-') else MASTER_TOWN.get(slug, '')
            hc = hubjson.get(town)
            intro = ''
            if hc:
                intro = ('<p style="font-size:1.05rem;line-height:1.65;margin:.9rem 0">%s</p>'
                         '<p style="margin:.6rem 0 1rem"><b>Local pickup tip:</b> %s</p>'
                         % (hc['blurb'], hc['tip']))
            title = rx(r'<title>(.*?)</title>', txt) or slug
            desc = rx(r'<meta name="description" content="([^"]*)"', txt)
            canon = rx(r'<link rel="canonical" href="([^"]*)"', txt) or (S['base'] + url_of(S, slug))
            jsonld = rx(r'<script type="application/ld\+json">(.*?)</script>', txt)
            body = content_of(txt, intro)
            if body is None: skipped += 1; continue
            short = title.split('|')[0].strip()
            head2 = swap_head(head_sh, title, desc, canon, jsonld)
            if site in ('glt', 'hlt'):
                head2 = fix_crumb(head2, short)
            extra = RXFIX.replace('ACCENT', S['accent']) if S['light'] else ''
            page = head2 + RSK + body + extra + tail_sh
            if APPLY:
                bd = os.path.join(BAK, site)
                os.makedirs(bd, exist_ok=True)
                bp = os.path.join(bd, slug + '.bak.html')
                if not os.path.exists(bp): shutil.copy2(f, bp)
                open(f, 'w', encoding='utf-8').write(page)
            done += 1
        print('%s: hubs_reskinned=%d skipped=%d not_generated=%d' % (site, done, skipped, notgen))

    # Phase IMG: responsive images everywhere
    IMGROOTS = ['/docker/getlondontransfer/html', '/docker/heathrowlicensedtaxis/html',
                '/docker/lutontaxi247/html', '/docker/lutontaxitransfers/html',
                '/docker/gatwick-airporttaxis/site', '/var/www/woodfordchauffeurcars.co.uk',
                '/docker/banburytaxis/site']
    IMGCSS = '<style id="imgfit1226">img{max-width:100%;height:auto}</style>'
    for root in IMGROOTS:
        if not os.path.isdir(root): print('IMG skip', root); continue
        fixed = had = 0
        for dirpath, dirs, files in os.walk(root):
            for fn in files:
                if not fn.endswith('.html'): continue
                p = os.path.join(dirpath, fn)
                try:
                    h = open(p, encoding='utf-8', errors='ignore').read()
                except Exception: continue
                if 'imgfit1226' in h: had += 1; continue
                if '</head>' not in h: continue
                h2 = h.replace('</head>', IMGCSS + '</head>', 1)
                if APPLY: open(p, 'w', encoding='utf-8').write(h2)
                fixed += 1
        print('IMG %s: added=%d already=%d' % (root, fixed, had))
    print('HUBSKIN1226', 'APPLIED' if APPLY else 'DRY')

main()
