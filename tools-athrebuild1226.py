#!/usr/bin/env python3
# athrebuild1226: rebuild the 55 not-indexed ATH route pages on the flagship
# (heathrow-to-central-london-taxi) layout:
#   hero -> intro -> Route Details at a Glance -> Pickup & Drop-off -> Journey Route
#   -> Pricing by Vehicle Type -> Other Routes You Might Need -> FAQ -> CTA -> More routes
# Keeps each page's head (title/meta/canonical), header, own CTA (fixed if it was the
# copied Heathrow->Central London one), hub links and footer. Replaces JSON-LD with
# TaxiService+OfferCatalog, FAQPage, BreadcrumbList.
# Inputs in /root/px/ath1226/: slugs.json, facts.json, gen-*.json ; /root/px/ds1226/*.json
# Dry run by default (prints report, writes previews to /root/px/ath1226/preview/);
# --apply writes. Backups /root/px/ath1226/bak/.
import re, os, sys, json, glob, html as H, shutil

APPLY = '--apply' in sys.argv
SITE = '/docker/airporttaxihire/site'
PX = '/root/px'
FLAG = 'heathrow-to-central-london-taxi'
BASE = 'https://airporttaxihire.com'
MARK = '<!--athrb1226-->'

slugs = json.load(open(f'{PX}/ath1226/slugs.json'))
facts = json.load(open(f'{PX}/ath1226/facts.json'))
gen = {}
for f in sorted(glob.glob(f'{PX}/ath1226/gen-*.json')):
    gen.update(json.load(open(f)))
ds = {}
for f in glob.glob(f'{PX}/ds1226/*.json'):
    if f.endswith('assign.json'): continue
    ds.update(json.load(open(f)))

def esc(s): return H.escape(s, quote=False)
def txt(s): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
def r5(x): return int(5 * round(x / 5.0))

PLACES = {'kings-cross': "King's Cross", 'london-city': 'London City Airport', 'london': 'London',
          'southampton-central': 'Southampton Central', 'harry-potter-studio-tour': 'Harry Potter Studio Tour',
          'southampton-cruise-port': 'Southampton Cruise Port', 'dover-cruise-port': 'Dover Cruise Port',
          'cruise-terminal': 'Cruise Terminal', 'city-of-london': 'City of London',
          'stratford-upon-avon': 'Stratford-upon-Avon', 'milton-keynes': 'Milton Keynes'}
def place(p):
    return PLACES.get(p, ' '.join(w.capitalize() for w in p.split('-')))
def ends(s):
    core = re.sub(r'-(taxi|transfer)$', '', s)
    a, b = core.split('-to-', 1)
    return place(a), place(b), a
AIRPORTS = {'heathrow': 'Heathrow', 'gatwick': 'Gatwick', 'stansted': 'Stansted', 'luton': 'Luton', 'london-city': 'London City'}
HUB = {'heathrow': ('heathrow-airport-taxi', 'Heathrow Airport Taxi'), 'gatwick': ('gatwick-airport-taxi', 'Gatwick Airport Taxi'),
       'stansted': ('stansted-airport-taxi', 'Stansted Airport Taxi'), 'luton': ('luton-airport-taxi', 'Luton Airport Taxi'),
       'london-city': ('london-city-airport-taxi', 'London City Airport Taxi')}
def hub(a): return HUB.get(a, ('airport-transfers', 'Airport Transfers'))

VEH = [('Standard Saloon', '1-4', '2 large + hand'), ('Estate Car', '1-4', '3 large + hand'),
       ('MPV / People Carrier', '1-6', '4 large + hand'), ('Executive (Mercedes/BMW)', '1-4', '2 large + hand'),
       ('8-Seat Minibus', '1-8', '8 large')]

# ---------- per-route data ----------
D = {}
problems = []
for s in slugs:
    fa, g = facts.get(s, {}), gen.get(s)
    if not g: problems.append(f'NOGEN {s}'); continue
    frm, to, a = ends(s)
    hm = None
    try:
        _h = open(f'{SITE}/{s}/index.html', encoding='utf-8').read()
        _hero = _h[_h.find('class="hero"'):][:1500]
        m = re.search(r'(\d{1,3})\s*miles', txt(_hero))
        hm = int(m.group(1)) if m else None
    except Exception:
        pass
    miles = hm or int(g['miles'])
    nums = [int(re.sub(r'\D', '', v)) for v in fa.get('prices', {}).values() if re.sub(r'\D', '', v)]
    if len(nums) >= 5:
        prices, src = nums[:5], 'page'
    else:
        sal = r5(16 + 1.45 * miles)
        prices, src = [sal + 15 * i for i in range(5)], 'pattern'
    dist = fa.get('dist') or f"{miles} miles"
    tm = fa.get('time') or g['time']
    D[s] = dict(frm=frm, to=to, a=a, name=f'{frm} to {to}', prices=prices, src=src, dist=dist, time=tm, g=g)

# ---------- flagship template pieces ----------
FH = open(f'{SITE}/{FLAG}/index.html', encoding='utf-8').read()
FB = FH[FH.find('<body'):]
FP = re.split(r'(?=<section)', FB)
def fsec(key):
    for p in FP:
        if key in p[:400]: return p[:p.find('</section>') + len('</section>')]
    raise SystemExit('flagship section missing: ' + key)
T_GLANCE = fsec('Route Details at a Glance')
T_PRICE = fsec('Pricing by Vehicle Type')
T_OTHER = fsec('Other Routes You Might Need')
T_FAQ = fsec('class="faq-section"')
T_CTA = next(p for p in FP if 'class="cta-section"' in p[:200])

def section(cls, h2, inner):
    c = f' class="{cls}"' if cls else ''
    return f'<section{c}><div class="container"><h2 class="section-title">{h2}</h2>{inner}</div></section>'
def paras(ps):
    out = []
    for i, p in enumerate(ps):
        st = '' if i == 0 else ' style="margin-top:16px"'
        out.append(f'<p{st}>{p}</p>')
    return ''.join(out)

def glance(d):
    s = T_GLANCE
    vals = {'Distance': esc(d['dist']), 'Journey Time': esc(d['time']), 'Saloon From': f"&pound;{d['prices'][0]}"}
    for k, v in vals.items():
        s = re.sub(r'(<h3>' + k + r'</h3>\s*<p[^>]*>)(.*?)(</p>)', lambda m: m.group(1) + v + m.group(3), s, count=1, flags=re.S)
    lab, val = ('Airport', AIRPORTS[d['a']] + ' (all terminals)' if d['a'] in ('heathrow', 'gatwick') else AIRPORTS[d['a']]) if d['a'] in AIRPORTS else ('Pickup', d['frm'])
    s = re.sub(r'(<h3>)Airport(</h3>\s*<p[^>]*>)(.*?)(</p>)', lambda m: m.group(1) + lab + m.group(2) + esc(val) + m.group(4), s, count=1, flags=re.S)
    return s

def pricing(d):
    s = T_PRICE
    rows = re.findall(r'<tr[^>]*>.*?</tr>', s, re.S)
    head = rows[0]
    body = ''.join(f'<tr><td>{v}</td><td>{p}</td><td>{l}</td><td>&pound;{d["prices"][i]}</td></tr>' for i, (v, p, l) in enumerate(VEH))
    tstart = s.find('<table'); tend = s.find('</table>')
    topen = s[tstart:s.find('>', tstart) + 1]
    s = s[:tstart] + topen + head + body + s[tend:]
    note = (f'<p style="margin-top:16px">Fares are fixed per vehicle, not per person, and include meet and greet, '
            f'flight tracking, free waiting time and all road charges. The price you are quoted for {esc(d["name"])} is the price you pay.</p>')
    return s.replace('</table>', '</table>' + note, 1)

def other(s0, d):
    g = d['a']
    sib = [x for x in D if x != s0 and D[x]['a'] == g]
    if len(sib) < 4: sib += [x for x in D if x != s0 and x not in sib and D[x]['to'] == d['to']]
    if len(sib) < 4: sib += [x for x in D if x != s0 and x not in sib]
    i = slugs.index(s0)
    sib = sorted(sib, key=lambda x: (slugs.index(x) - i) % len(slugs))[:5]
    s = T_OTHER
    rows = re.findall(r'<tr[^>]*>.*?</tr>', s, re.S)
    body = ''.join(f'<tr><td><a href="/{x}/">{esc(D[x]["name"])} Taxi</a></td><td>{esc(D[x]["dist"])}</td><td>{esc(D[x]["time"])}</td><td>&pound;{D[x]["prices"][0]}</td></tr>' for x in sib)
    tstart = s.find('<table'); tend = s.find('</table>')
    topen = s[tstart:s.find('>', tstart) + 1]
    hb, hl = hub(g)
    tail = f'<p style="margin-top:16px">See every route on the <a href="/{hb}/">{hl}</a> page.</p>'
    return s[:tstart] + topen + rows[0] + body + '</table>' + tail + s[tend + len('</table>'):]

def faqblock(qa):
    s = T_FAQ
    items = ''.join(f'<details class="faq-item"><summary>{esc(q)}</summary><p>{a}</p></details>' for q, a in qa)
    first = s.find('<details'); last = s.rfind('</details>') + len('</details>')
    return s[:first] + items + s[last:]

def cta_fix(c, d):
    c = c.replace('Heathrow to Central London', esc(d['name'])).replace('&pound;60', f"&pound;{d['prices'][0]}")
    return c

def ldjson(s0, d, qa):
    url = f'{BASE}/{s0}/'
    hb, hl = hub(d['a'])
    svc = {"@context": "https://schema.org", "@type": "TaxiService", "name": f"{d['name']} Taxi",
           "url": url, "serviceType": "Airport transfer",
           "provider": {"@type": "LocalBusiness", "name": "Airport Taxi Hire", "url": BASE + "/"},
           "areaServed": [{"@type": "Place", "name": d['frm']}, {"@type": "Place", "name": d['to']}],
           "offers": {"@type": "OfferCatalog", "name": f"{d['name']} fixed fares", "itemListElement": [
               {"@type": "Offer", "name": v[0], "priceCurrency": "GBP", "price": str(d['prices'][i]),
                "priceSpecification": {"@type": "PriceSpecification", "priceCurrency": "GBP", "minPrice": str(d['prices'][i])}}
               for i, v in enumerate(VEH)]}}
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": txt(a)}} for q, a in qa]}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": hl, "item": f"{BASE}/{hb}/"},
        {"@type": "ListItem", "position": 3, "name": f"{d['name']} Taxi", "item": url}]}
    return ''.join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in (svc, faq, bc))

def details_from(chunk):
    out = []
    for m in re.finditer(r'<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>', chunk, re.S):
        a = re.sub(r'^\s*<p[^>]*>|</p>\s*$', '', m.group(2).strip())
        out.append((txt(m.group(1)), a.strip()))
    return out
def ps_from(chunk):
    return [m.group(1).strip() for m in re.finditer(r'<p(?:\s[^>]*)?>(.*?)</p>', chunk, re.S) if len(txt(m.group(1))) > 40]

# ---------- build ----------
os.makedirs(f'{PX}/ath1226/preview', exist_ok=True)
os.makedirs(f'{PX}/ath1226/bak', exist_ok=True)
rep = []
for s0 in slugs:
    if s0 not in D: continue
    d = D[s0]; g = d['g']
    p = f'{SITE}/{s0}/index.html'
    h = open(p, encoding='utf-8').read()
    if MARK in h: rep.append((s0, 'already')); continue
    head, body = h[:h.find('<body')], h[h.find('<body'):]
    parts = re.split(r'(?=<section|<!--[a-z0-9]+-->)', body)
    hdr = parts[0]
    hero = next(x for x in parts if 'class="hero"' in x[:120])
    cta = next(x for x in parts if 'class="cta-section"' in x[:200])
    rel_i = max(i for i, x in enumerate(parts) if 'More routes' in x)
    rel = parts[rel_i]
    hero_i, cta_i = parts.index(hero), parts.index(cta)
    removed = ''.join(x for i, x in enumerate(parts) if i not in (0, hero_i, cta_i, rel_i))
    # old content reused
    intro_old = parts[hero_i + 1] if hero_i + 1 not in (cta_i, rel_i) else ''
    old_intro_ps = ps_from(intro_old)[:3]
    deep = next((x for x in parts if 'deep1224' in x[:80]), '')
    deep_ps = ps_from(deep)
    old_faq = details_from(removed)
    dsx = ds.get(s0, {})
    # hero h1
    newh1 = f"{esc(d['name'])} Taxi &mdash; From &pound;{d['prices'][0]}"
    hero2 = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + newh1 + m.group(2), hero, count=1, flags=re.S)
    # cta: own if route-specific, else fixed flagship copy
    bad = 'Heathrow to Central London' in cta and s0 != FLAG
    cta2 = cta_fix(cta, d) if bad else cta
    # rel: keep only up to its </section>, rest is footer
    rend = rel.find('</section>') + len('</section>')
    rel_sec, footer = rel[:rend], rel[rend:]
    # FAQs
    pf = d['prices']
    qa = [(f"How much is a taxi from {d['frm']} to {d['to']}?",
           f"Fixed fares start from &pound;{pf[0]} in a standard saloon, &pound;{pf[1]} in an estate, &pound;{pf[2]} in an MPV, "
           f"&pound;{pf[3]} for an executive car and &pound;{pf[4]} for an 8-seat minibus. The fare is per vehicle and includes waiting time and road charges.")]
    seen = {qa[0][0].lower()}
    pool = [(x['q'], esc(x['a'])) for x in g['faqs']]
    if dsx.get('q'): pool.append((dsx['q'], esc(dsx['a'])))
    pool += [(q, a) for q, a in old_faq if not re.search(r'(much|cost|price|fare)', q, re.I)]
    for q, a in pool:
        k = re.sub(r'\W', '', q.lower())
        if k in seen or not a: continue
        seen.add(k); qa.append((q, a))
        if len(qa) >= 14: break
    # sections
    intro = section('', f"{esc(d['name'])} Taxi", paras([esc(g['intro1']), esc(g['intro2']), esc(g['intro3'])] + old_intro_ps))
    half = len(deep_ps) // 2
    pick = section('', 'Pickup &amp; Drop-off Information', paras([esc(g['pickup'])] + ([esc(dsx['p2'])] if dsx.get('p2') else []) + deep_ps[:half]))
    jour = section('bg-light', 'Journey Route &amp; What to Expect', paras(([esc(dsx['p1'])] if dsx.get('p1') else []) + [esc(g['journey'])] + deep_ps[half:]))
    newbody = (hdr + hero2 + MARK + intro + glance(d) + pick + jour + pricing(d) + other(s0, d) + faqblock(qa)
               + cta2 + rel_sec + footer)
    head2 = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    head2 = head2.replace('</head>', ldjson(s0, d, qa) + '</head>', 1)
    out = head2 + newbody
    w0, w1 = len(txt(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)).split()), len(txt(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', out, flags=re.S)).split())
    resid = out.count('Heathrow to Central London')
    open(f'{PX}/ath1226/preview/{s0}.html', 'w', encoding='utf-8').write(out)
    rep.append((s0, f"{d['src']:7} £{'/'.join(map(str, pf))} {d['dist']:>9} words {w0}->{w1} faq {len(qa)} cta-fixed {int(bad)} resid {resid}"))
    if APPLY:
        b = f'{PX}/ath1226/bak/{s0}.html'
        if not os.path.exists(b): shutil.copy2(p, b)
        open(p, 'w', encoding='utf-8').write(out)
for s0, r in rep: print(s0[:36].ljust(36), r)
for x in problems: print(x)
print(f"built {sum(1 for _, r in rep if r != 'already')} problems {len(problems)} " + ('APPLIED' if APPLY else 'DRY'))
