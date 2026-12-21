#!/usr/bin/env python3
"""London borough transfers page: remove non-London / category entries, fix names, put
booking + trust above the fold, borough hub grid, collapse the 500 route links into
accordions. Also fix the same misspelt place names site-wide (visible text only)."""
import re, glob, os, shutil, html as H

ROOT = '/var/www/rushxo.co.uk'
F = ROOT + '/london-borough-transfers.html'
BOOK = '/rushxo-booking.html'
TP = 'https://uk.trustpilot.com/review/rushxo.com'

NON_LONDON = ['Stratford Upon Avon', 'Stratford-upon-Avon', 'Portman Road', 'Dartford', 'Liverpool Lime',
              'Ipswich', 'Southend', 'Gravesend', 'Maidstone', 'Reading', 'Oxford', 'Cambridge', 'Brighton']
def bad(txt):
    return any(k.lower() in txt.lower() for k in NON_LONDON) or re.search(r'\bHotels\b', txt)

FIXES = [('Elephant Castle', 'Elephant &amp; Castle'), ('Wimbledon Aeltc', 'Wimbledon AELTC'),
         ('Aeltc', 'AELTC'), ('Bst Hyde Park', 'BST Hyde Park'), ('City Of London', 'City of London')]

# ---------- site-wide name fixes (visible text; URLs are lowercase so untouched) ----------
nfix = 0
for f in glob.glob(ROOT + '/**/*.html', recursive=True):
    s = open(f, encoding='utf-8', errors='ignore').read()
    o = s
    for a, b in FIXES:
        s = s.replace(a, b)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        nfix += 1
print('name fixes on', nfix, 'pages')

# ---------- borough page ----------
s = open(F, encoding='utf-8', errors='ignore').read()
shutil.copy(F, F + '.bak-review')
if 'rx-acc' in s:
    print('already done'); raise SystemExit

GRP = re.compile(r'<h3 class="grp">(.+?) <span class="cnt">\((\d+)\)</span></h3>((?:<img[^>]*>)?)<ul class="rl">(.*?)</ul>', re.S)
groups = list(GRP.finditer(s))
dropped_g = dropped_i = 0
new = []
for m in groups:
    name, img, body = m.group(1), m.group(3), m.group(4)
    if bad(name):
        new.append((m, None)); dropped_g += 1; continue
    items = re.findall(r'<li>.*?</li>', body, re.S)
    keep = [li for li in items if not bad(re.sub(r'<[^>]+>', '', li))]
    dropped_i += len(items) - len(keep)
    if not keep:
        new.append((m, None)); dropped_g += 1; continue
    blk = (f'<details class="rx-acc"><summary><h3 class="grp">{name} <span class="cnt">({len(keep)})</span></h3></summary>'
           f'{img}<ul class="rl">{"".join(keep)}</ul></details>')
    new.append((m, blk))

# rebuild, wrapping consecutive groups in a grid
out, pos, in_run = [], 0, False
for i, (m, blk) in enumerate(new):
    gap = s[pos:m.start()]
    if in_run and gap.strip():
        out.append('</div>'); in_run = False
    out.append(gap)
    if blk:
        if not in_run:
            out.append('<div class="rx-accgrid">'); in_run = True
        out.append(blk)
    pos = m.end()
if in_run:
    out.append('</div>')
out.append(s[pos:])
s = ''.join(out)

# section totals
def retotal(label_re):
    global s
    m = re.search(label_re, s)
    if not m: return
    end = s.find('<h2', m.end())
    seg = s[m.end(): end if end > 0 else len(s)]
    total = len(re.findall(r'<li>', seg))
    s = s[:m.start()] + re.sub(r'\(\d+\)', f'({total})', m.group(0), count=1) + s[m.end():]
retotal(r'<h2[^>]*>Transfers to London areas \(\d+\)</h2>')
retotal(r'<h2[^>]*>From London areas to the airports \(\d+\)</h2>')

# above-the-fold booking + trust + borough grid, inserted before the first route section heading
BOROUGHS = '''barnet barking-and-dagenham bexley brent bromley camden city-of-london croydon ealing enfield greenwich
hackney hammersmith-and-fulham haringey harrow havering hillingdon hounslow islington kensington-and-chelsea
kingston-upon-thames lambeth lewisham merton newham redbridge richmond-upon-thames southwark sutton tower-hamlets
waltham-forest wandsworth westminster'''.split()
def nice(sl):
    return ' '.join(w if w in ('and', 'upon', 'of') else w.capitalize() for w in sl.split('-'))
cards = []
for b in BOROUGHS:
    if not os.path.isfile(f'{ROOT}/{b}-transfers.html'):
        continue
    ph = next((f'/photos/{b}{e}' for e in ('.jpg', '.jpeg', '.webp') if os.path.isfile(f'{ROOT}/photos/{b}{e}')), None)
    img = (f'<img src="{ph}" alt="{nice(b)} transfers" loading="lazy">' if ph else '<span class="ph"></span>')
    cards.append(f'<a class="rx-bc" href="/{b}-transfers.html">{img}<span>{nice(b)}</span></a>')

CTA = f'''<section class="rx-top">
<h2>Fixed-price transfers from every London borough</h2>
<p class="rx-sub">Tell us where you are and where you are going &mdash; your fare is fixed and confirmed before you travel, for the whole car.</p>
<div class="rx-btns"><a class="rx-b1" href="{BOOK}">Book now</a><a class="rx-b2" href="#" data-w="1" rel="nofollow noopener">WhatsApp us</a></div>
<ul class="rx-trustl"><li>Fixed fare agreed before you travel</li><li>Named driver &amp; live tracking</li><li>Flight tracking &amp; free waiting</li><li>Free cancellation up to 24 hours before</li>
<li><a href="{TP}" target="_blank" rel="noopener">Read our reviews on Trustpilot &rarr;</a></li></ul>
<h3 class="rx-h3">Choose your borough</h3>
<div class="rx-bgrid">{''.join(cards)}</div>
<p class="rx-more">Or browse every individual route below.</p>
</section>'''
first = re.search(r'<h2[^>]*>Transfers to London areas', s) or re.search(r'<div class="rx-accgrid">', s)
s = s[:first.start()] + CTA + s[first.start():]

CSS = '''<style id="rx-borough">
.rx-top{margin:0 0 2.5rem}.rx-top h2{margin-bottom:.4rem}.rx-sub{font-size:1.08rem;margin-bottom:1rem}
.rx-btns{display:flex;gap:12px;flex-wrap:wrap;margin:1rem 0}
.rx-btns a{padding:14px 26px;border-radius:10px;font-weight:800;text-decoration:none;font-size:1.05rem}
.rx-b1{background:#f2c14e;color:#0a1a33!important;box-shadow:0 4px 16px rgba(242,193,78,.45)}.rx-b2{background:#25D366;color:#fff!important}
.rx-trustl{list-style:none;padding:0;margin:.8rem 0 1.6rem;display:flex;flex-wrap:wrap;gap:8px}
.rx-trustl li{background:rgba(212,169,74,.12);border:1px solid #d4a94a;border-radius:999px;padding:.35rem .85rem;font-size:.9rem}
.rx-h3{margin:1.4rem 0 .8rem}
.rx-bgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.rx-bc{display:block;border-radius:12px;overflow:hidden;background:#0a1a33;color:#fff!important;text-decoration:none;box-shadow:0 4px 14px rgba(10,26,51,.15);transition:transform .15s}
.rx-bc:hover{transform:translateY(-3px)}
.rx-bc img,.rx-bc .ph{display:block;width:100%;height:96px;object-fit:cover;background:linear-gradient(135deg,#14284a,#0a1a33)}
.rx-bc span{display:block;padding:.55rem .7rem;font-weight:700;font-size:.92rem}
.rx-more{margin-top:1.2rem;opacity:.8}
.rx-accgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;align-items:start;margin:1rem 0 2rem}
.rx-acc{border:1px solid rgba(212,169,74,.45);border-radius:10px;padding:.2rem .9rem;background:rgba(255,255,255,.03)}
.rx-acc summary{cursor:pointer;list-style:none}.rx-acc summary::-webkit-details-marker{display:none}
.rx-acc summary h3{display:inline;margin:0!important;font-size:1rem}
.rx-acc summary:after{content:"+";float:right;font-weight:800;color:#d4a94a}.rx-acc[open] summary:after{content:"\\2212"}
.rx-acc ul.rl{margin:.5rem 0 .6rem}
</style>'''
s = s.replace('</head>', CSS + '</head>', 1)
if 'rx-wa.js' not in s:
    s = s.replace('</body>', '<script src="/assets/rx-wa.js" defer></script></body>', 1)

# headline repositioning
s = re.sub(r'(<h1[^>]*>)(.*?)(</h1>)', r'\1Fixed-Price Transfers From Every London Borough\3', s, count=1, flags=re.S)
s = re.sub(r'<title>.*?</title>', '<title>London Borough Transfers | Fixed-Price Taxis From Every Borough | Rushxo</title>', s, count=1, flags=re.S)

open(F, 'w', encoding='utf-8').write(s)
print('groups removed', dropped_g, '| route links removed', dropped_i, '| borough cards', len(cards))
