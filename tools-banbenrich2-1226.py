#!/usr/bin/env python3
# banbenrich1226: deepen thin Banbury Taxis route pages in the site's own style.
# - New "guide" section after section#s1 (or before #faq): who travels, area guide, planning,
#   pickup/drop-off, route.
# - 5 route-specific FAQs appended to section#faq, and to the page's FAQPage JSON-LD if present.
# Input: /root/px/banb1226/gen2.json  ({slug:{intro1,intro2,intro3,pickup,journey,faqs:[{q,a}]}})
# Dry by default; --apply writes. Backups /root/px/banb1226/bak/.
import re, os, sys, json, html as H, shutil
SITE = '/docker/banburytaxis/site'
D = '/root/px/banb1226'
MARK = '<!--banbx2_1226-->'
APPLY = '--apply' in sys.argv
gen = json.load(open(f'{D}/gen2.json'))
os.makedirs(f'{D}/bak2', exist_ok=True)
def nm(l):
    t = re.sub(r'-(taxi|taxi-price)$', '', l).replace('-', ' ')
    t = t.title().replace(' To ', ' to ').replace('Nec ', 'NEC ').replace('Upon', 'upon')
    return t + ' taxi'
def esc(s): return H.escape(s, quote=False)
def txt(s): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
P = ' style="margin:0 0 1em"'
n = 0
for s, g in gen.items():
    p = f'{SITE}/{s}/index.html'
    if not os.path.exists(p): print('NOFILE', s); continue
    h = open(p, encoding='utf-8').read()
    if MARK in h: print('already', s); continue
    w0 = len(txt(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)).split())
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    name = re.sub(r'\s*[\u2014|-].*$', '', txt(m.group(1))) if m else s.replace('-', ' ').title()
    sec = (f'{MARK}<section class="sec sec--white" id="guide"><div class="wrap">'
           f'<h2>{esc(name)}: who travels and why</h2><p{P}>{esc(g["intro1"])}</p><p{P}>{esc(g["intro2"])}</p>'
           f'<h3>Planning your trip</h3><p{P}>{esc(g["intro3"])}</p>'
           f'<h3>Pickup and drop-off</h3><p{P}>{esc(g["pickup"])}</p>'
           f'<h3>The route</h3><p{P}>{esc(g["journey"])}</p>'
           f'<h3>Related journeys</h3><p{P}>' + ' · '.join(
               f'<a href="/{l}/">{esc(nm(l))}</a>' for l in g.get('links', []) if os.path.exists(f'{SITE}/{l}/index.html'))
           + ' · <a href="/routes/">All Banbury routes</a> · <a href="/airports/">Airport transfers</a></p></div></section>')
    i = h.find('id="s1"')
    if i > 0:
        e = h.find('</section>', i) + len('</section>')
    else:
        e = h.rfind('<section', 0, h.find('id="faq"'))
    if e <= 0: print('NOANCHOR', s); continue
    h2 = h[:e] + sec + h[e:]
    # FAQs into visible FAQ section
    fi = h2.find('id="faq"')
    if fi > 0:
        fe = h2.find('</div></section>', fi)
        existing = {txt(q).lower() for q in re.findall(r'<h3>(.*?)</h3>', h2[fi:fe], re.S)}
        add = [f for f in g['faqs'] if f['q'].lower() not in existing]
        items = ''.join(f'<h3>{esc(f["q"])}</h3><p{P}>{esc(f["a"])}</p>' for f in add)
        h2 = h2[:fe] + items + h2[fe:]
        # FAQPage JSON-LD
        def addld(mo):
            try:
                o = json.loads(mo.group(1))
            except Exception:
                return mo.group(0)
            objs = o if isinstance(o, list) else [o]
            hit = False
            for ob in objs:
                for cand in ([ob] + ob.get('@graph', [])) if isinstance(ob, dict) else []:
                    if isinstance(cand, dict) and cand.get('@type') == 'FAQPage':
                        cand.setdefault('mainEntity', []).extend(
                            {"@type": "Question", "name": f['q'], "acceptedAnswer": {"@type": "Answer", "text": f['a']}} for f in add)
                        hit = True
            return ('<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>') if hit else mo.group(0)
        h2 = re.sub(r'<script type="application/ld\+json">(.*?)</script>', addld, h2, flags=re.S)
    w1 = len(txt(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h2, flags=re.S)).split())
    print(f'{s:44} words {w0}->{w1}')
    n += 1
    if APPLY:
        b = f'{D}/bak2/{s}.html'
        if not os.path.exists(b): shutil.copy2(p, b)
        open(p, 'w', encoding='utf-8').write(h2)
print('built', n, 'APPLIED' if APPLY else 'DRY')
