#!/usr/bin/env python3
# banbhub2: put the 20 enriched Banbury pages one click from the homepage and /routes/,
# and refresh their sitemap lastmod. --apply writes. Backups /root/px/banb1226/bak2/.
import os, re, sys, shutil, datetime
SITE = '/docker/banburytaxis/site'; MARK = '<!--banbhub2-->'; APPLY = '--apply' in sys.argv
G = [('Stations', ['banbury-to-oxford-station-taxi', 'banbury-to-bicester-north-station-taxi', 'banbury-to-leamington-spa-station-taxi']),
     ('Towns and cities', ['banbury-to-warwick-taxi', 'banbury-to-coventry-taxi', 'banbury-to-northampton-taxi', 'banbury-to-milton-keynes-taxi',
                           'banbury-to-stratford-upon-avon-taxi', 'banbury-to-cheltenham-taxi', 'banbury-to-cambridge-taxi', 'banbury-to-bath-taxi',
                           'banbury-to-bristol-taxi', 'banbury-to-cardiff-taxi', 'banbury-to-leeds-taxi', 'banbury-to-liverpool-taxi']),
     ('Days out and venues', ['blenheim-palace-taxi', 'daylesford-organic-taxi', 'cheltenham-racecourse-taxi', 'bicester-village-without-a-car']),
     ('Airports', ['kidlington-to-birmingham-airport-taxi-price'])]
def nm(l):
    if l == 'bicester-village-without-a-car': return 'Bicester Village without a car'
    if l == 'kidlington-to-birmingham-airport-taxi-price': return 'Kidlington to Birmingham Airport'
    t = re.sub(r'-taxi$', '', l).replace('-', ' ').title().replace(' To ', ' to ').replace('Upon', 'upon')
    return t
cols = ''.join(f'<div style="min-width:200px;flex:1"><h3 style="font-size:1rem;margin:0 0 .4em">{h}</h3><ul style="margin:0;padding-left:1.1em">'
               + ''.join(f'<li><a href="/{l}/">{nm(l)}</a></li>' for l in ls) + '</ul></div>' for h, ls in G)
block = (f'{MARK}<section class="sec sec--white" id="popular-journeys"><div class="wrap"><h2>Popular journeys from Banbury</h2>'
         f'<div style="display:flex;flex-wrap:wrap;gap:1.2rem">{cols}</div>'
         '<p style="margin-top:1em"><a href="/routes/">See every Banbury route</a> · <a href="/airports/">Airport transfers</a></p></div></section>')
os.makedirs('/root/px/banb1226/bak2', exist_ok=True)
for page in ('index.html', 'routes/index.html'):
    p = f'{SITE}/{page}'; h = open(p, encoding='utf-8').read()
    if MARK in h: print('already', page); continue
    i = h.rfind('</main>')
    if i < 0: i = h.rfind('<footer')
    if i < 0: print('NOANCHOR', page); continue
    h2 = h[:i] + block + h[i:]
    print(page, 'add', block.count('<li>'), 'links')
    if APPLY: shutil.copy2(p, '/root/px/banb1226/bak2/' + page.replace('/', '_')); open(p, 'w', encoding='utf-8').write(h2)
# sitemap
sp = f'{SITE}/sitemap.xml'; s = open(sp, encoding='utf-8').read(); today = datetime.date.today().isoformat(); n = miss = 0
for _, ls in G:
    for l in ls:
        m = re.search(rf'(<url>\s*<loc>https://[^<]*/{re.escape(l)}/</loc>)(\s*<lastmod>[^<]*</lastmod>)?', s)
        if not m: miss += 1; print('not in sitemap', l); continue
        s = s[:m.start()] + m.group(1) + f'<lastmod>{today}</lastmod>' + s[m.end():]; n += 1
print('sitemap lastmod', n, 'missing', miss)
if APPLY: shutil.copy2(sp, '/root/px/banb1226/bak2/sitemap.xml'); open(sp, 'w', encoding='utf-8').write(s); print('APPLIED')
