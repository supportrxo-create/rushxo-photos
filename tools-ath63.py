#!/usr/bin/env python3
# tools-ath63.py - enrich airporttaxihire.com's not-indexed route pages with unique
# route facts, tap-open FAQs and same-site related links, and link them back from the
# airport hub pages. Internal links only. Dry run by default; --apply writes.
import json, os, sys, shutil, hashlib

SITE = os.environ.get('ATH_SITE', '/docker/airporttaxihire/site')
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools-ath63-data.json')
MARK = '<!--ath-enrich-20261225-->'
HUBMARK = '<!--ath-hublinks-20261225-->'
APPLY = '--apply' in sys.argv
BK = os.environ.get('ATH_BK', '/root/px/ath63')
os.makedirs(BK, exist_ok=True)

data = json.load(open(DATA))
existing = {d for d in os.listdir(SITE) if os.path.isfile(os.path.join(SITE, d, 'index.html'))}

def tok(slug):
    base = slug
    for suf in ('-taxi', '-transfer', '-cruise-port', '-studio-tour'):
        if base.endswith(suf):
            base = base[:-len(suf)]
    parts = base.split('-to-')
    return (parts[0], parts[1] if len(parts) > 1 else '')

def related(slug):
    o, d = tok(slug)
    out = []
    for s in sorted(existing):
        if s == slug or '-to-' not in s:
            continue
        so, sd = tok(s)
        if so == o or (d and (sd == d or so == d)):
            out.append(s)
    return out[:6]

def nice(slug):
    o, d = tok(slug)
    return o.replace('-', ' ').title(), d.replace('-', ' ').title()

Q1 = ["How long does a taxi from {o} to {d} take?",
      "What is the journey time from {o} to {d}?",
      "How long is the drive from {o} to {d}?"]
A1 = ["Around {m} minutes in normal traffic. {note}",
      "Plan for roughly {m} minutes door to door, more in the rush hour. {note}",
      "Most trips take about {m} minutes. {note}"]
Q2 = ["Is the fare fixed for this route?",
      "Will the price change on the day?",
      "Is the price agreed before I travel?"]
A2 = ["Yes. The fare is agreed when you book and does not change on the day, whatever the traffic does over the {mi}-mile journey.",
      "You get a fixed quote when you book, and that is what you pay for the full {mi} miles.",
      "Yes. Your quote is locked in at booking, so the {mi}-mile trip costs the same even if the road is slow."]
Q3 = ["Do you track my flight for this transfer?",
      "What happens if my flight is delayed?",
      "Will the driver wait if my plane lands late?"]
A3 = ["On airport pickups the driver tracks your flight and adjusts the pickup time, then meets you in arrivals with a name board.",
      "We watch the flight and move the pickup to the actual landing time, so a delay does not cost you the car.",
      "Yes. Flight tracking is included, and the driver meets you in arrivals once you have landed."]

def faq(slug, o, d, m, mi, note):
    h = int(hashlib.md5(slug.encode()).hexdigest(), 16)
    rows = []
    for qs, as_, k in ((Q1, A1, h % 3), (Q2, A2, (h // 3) % 3), (Q3, A3, (h // 9) % 3)):
        q = qs[k].format(o=o, d=d)
        a = as_[k].format(o=o, d=d, m=m, mi=mi, note=note)
        rows.append('<details><summary>%s</summary><p>%s</p></details>' % (q, a))
    return ''.join(rows)

def block(slug):
    o, d, mi, m, note = data[slug]
    rel = related(slug)
    rl = ''.join('<a href="/%s/">%s &rarr; %s</a>' % (s, nice(s)[0], nice(s)[1]) for s in rel)
    relhtml = ('<h3>More routes like this</h3><div class="ax-rel">%s</div>' % rl) if rel else ''
    sid = 'ax' + hashlib.md5(slug.encode()).hexdigest()[:6]
    return '''<section id="%s" class="ax-facts">%s<style>
.ax-facts{background:#f5f7fb;border-top:3px solid #e67e22;padding:26px 16px;font-family:system-ui,Arial,sans-serif;color:#1a1a2e}
.ax-facts .axw{max-width:960px;margin:0 auto}
.ax-facts h2{font-size:1.4rem;margin:0 0 14px}
.ax-facts .axchips{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 14px}
.ax-facts .axc{background:#fff;border:1px solid #d8deea;border-radius:12px;padding:12px 18px;min-width:130px;transition:transform .2s,box-shadow .2s}
.ax-facts .axc:hover{transform:translateY(-3px);box-shadow:0 6px 16px rgba(26,26,46,.12)}
.ax-facts .axc b{display:block;font-size:1.5rem;color:#e67e22}
.ax-facts .axc span{font-size:.85rem;color:#4a5268}
.ax-facts .axnote{background:#fff;border-left:4px solid #e67e22;border-radius:0 10px 10px 0;padding:12px 14px;margin:0 0 16px;font-size:.98rem}
.ax-facts details{background:#fff;border:1px solid #d8deea;border-radius:10px;margin:0 0 8px;padding:0}
.ax-facts summary{cursor:pointer;font-weight:700;padding:12px 14px;list-style:none;position:relative}
.ax-facts summary::after{content:"+";position:absolute;right:14px;color:#e67e22;font-weight:900}
.ax-facts details[open] summary::after{content:"\\2212"}
.ax-facts details p{margin:0;padding:0 14px 12px;color:#333}
.ax-facts h3{font-size:1.05rem;margin:18px 0 8px}
.ax-facts .ax-rel{display:flex;flex-wrap:wrap;gap:8px}
.ax-facts .ax-rel a{background:#1a1a2e;color:#fff;text-decoration:none;font-size:.88rem;padding:8px 14px;border-radius:999px;transition:background .2s}
.ax-facts .ax-rel a:hover{background:#e67e22}
</style><div class="axw"><h2>%s to %s at a glance</h2>
<div class="axchips"><div class="axc"><b data-ax="%s">0</b><span>miles by road</span></div><div class="axc"><b data-ax="%s">0</b><span>minutes, typical</span></div><div class="axc"><b>24/7</b><span>pre-book any time</span></div></div>
<p class="axnote">%s</p>
%s
%s</div>
<script>(function(){var s=document.getElementById('%s');if(!s)return;var ns=s.querySelectorAll('[data-ax]');function run(el){var t=+el.dataset.ax,v=0,st=Math.max(1,Math.round(t/30));var iv=setInterval(function(){v+=st;if(v>=t){v=t;clearInterval(iv)}el.textContent=v},28)}
if(matchMedia('(prefers-reduced-motion: reduce)').matches||!('IntersectionObserver'in window)){ns.forEach(function(e){e.textContent=e.dataset.ax});return}
var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){ns.forEach(run);o.disconnect()}})},{threshold:.3});o.observe(s)})();</script></section>''' % (
        sid, MARK, o, d, mi, m, note, faq(slug, o, d, m, mi, note), relhtml, sid)

HUBS = {'heathrow-airport-taxi': 'heathrow', 'gatwick-airport-taxi': 'gatwick',
        'airport-transfers': None, 'airport-to-central-london-taxi-fares': None}

def hubblock(hub, pref, done):
    picks = [s for s in done if pref is None or s.startswith(pref)]
    if pref is None:
        picks = picks[:20]
    if not picks:
        return None
    links = ''.join('<li><a href="/%s/">%s to %s</a></li>' % (s, nice(s)[0], nice(s)[1]) for s in picks)
    return '''<section class="ax-hublinks">%s<style>
.ax-hublinks{padding:24px 16px;font-family:system-ui,Arial,sans-serif;background:#fff;color:#1a1a2e}
.ax-hublinks .axw{max-width:960px;margin:0 auto}
.ax-hublinks h2{font-size:1.25rem;margin:0 0 10px}
.ax-hublinks ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:6px}
.ax-hublinks a{color:#1a1a2e;text-decoration:none;display:block;padding:9px 12px;border:1px solid #e3e7f0;border-radius:8px;transition:border-color .2s,color .2s}
.ax-hublinks a:hover{border-color:#e67e22;color:#e67e22}
</style><div class="axw"><h2>Popular routes we cover</h2><ul>%s</ul></div></section>''' % (HUBMARK, links)

done = []
for slug in sorted(data):
    p = os.path.join(SITE, slug, 'index.html')
    if slug not in existing:
        print('MISSING', slug); continue
    s = open(p, encoding='utf-8', errors='replace').read()
    if MARK in s:
        print('ALREADY', slug); done.append(slug); continue
    if '</body>' not in s:
        print('NOBODY', slug); continue
    b = block(slug)
    print(('APPLY ' if APPLY else 'DRY   ') + slug, '| rel:', len(related(slug)))
    if APPLY:
        shutil.copy2(p, os.path.join(BK, slug + '.html'))
        open(p, 'w', encoding='utf-8').write(s.replace('</body>', b + '</body>', 1))
    done.append(slug)

for hub, pref in HUBS.items():
    p = os.path.join(SITE, hub, 'index.html')
    if not os.path.isfile(p):
        print('HUB-MISSING', hub); continue
    s = open(p, encoding='utf-8', errors='replace').read()
    if HUBMARK in s:
        print('HUB-ALREADY', hub); continue
    hb = hubblock(hub, pref, done)
    if not hb or '</body>' not in s:
        print('HUB-SKIP', hub); continue
    print(('HUB-APPLY ' if APPLY else 'HUB-DRY   ') + hub)
    if APPLY:
        shutil.copy2(p, os.path.join(BK, 'hub-' + hub + '.html'))
        open(p, 'w', encoding='utf-8').write(s.replace('</body>', hb + '</body>', 1))
print('DONE enriched=%d' % len(done))
