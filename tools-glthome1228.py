#!/usr/bin/env python3
"""GLT homepage: add the missing meta description and surface the
informational pages that are actually earning clicks. Reversible. [--apply] [--undo]"""
import os,re,sys
APPLY='--apply' in sys.argv; UNDO='--undo' in sys.argv
F='/docker/getlondontransfer/html/index.html'
MD='<!--gltmeta1228-->'; MB='<!--glthub1228-->'

DESC=("Fixed-fare London airport transfers with licensed drivers. Price agreed when you book, "
      "flight tracking, meet and greet in arrivals, and cars sized for groups and luggage. "
      "Heathrow, Gatwick, Stansted, Luton, London City and Southend.")

# pages proven to earn clicks or rank on page 1 (from Search Console)
WINNERS=[
 ("/blog/heathrow-express-vs-piccadilly-line.html","Heathrow Express vs Piccadilly line","Which is actually quicker to your door, and when the train stops being cheaper."),
 ("/blog/heathrow-terminal-walking-times.html","Heathrow terminal walking times","How long it really takes between gates, terminals and the car."),
 ("/blog/gatwick-express-vs-southern-thameslink.html","Gatwick Express vs Southern &amp; Thameslink","Three trains, three prices, and the one that suits your luggage."),
 ("/closest-airport-to-o2-arena.html","Closest airport to the O2 Arena","Road distance from all six London airports, not straight-line."),
 ("/nearest-airport-to-tower-bridge.html","Nearest airport to Tower Bridge","Which airport actually gets you there fastest."),
 ("/how-early-arrive-luton.html","How early to arrive at Luton","Working back from your flight to a pickup time."),
 ("/blog/extreme-day-trips-from-london.html","Extreme day trips from London","Out and back in a day, and what it takes to make it work."),
 ("/best-london-taxi-app.html","Choosing a London taxi app","What the apps do well, and where a booked car still wins."),
]
CSS = """<style>
.gh{max-width:1040px;margin:2rem auto;padding:0 1rem}
.gh h2{color:#10395c}
.gh-sub{color:#4a5560;margin:.2rem 0 1.1rem}
.gh-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(248px,1fr));gap:.8rem;padding:0;list-style:none;margin:0}
.gh-grid li{margin:0}
.gh-grid a{display:block;height:100%;background:#fff;border:1px solid #dbe3ea;border-left:4px solid #10395c;border-radius:7px;padding:.85rem 1rem;text-decoration:none;color:inherit;transition:box-shadow .15s,transform .15s}
.gh-grid a:hover,.gh-grid a:focus{box-shadow:0 3px 12px rgba(16,57,92,.14);transform:translateY(-2px)}
.gh-grid strong{display:block;color:#10395c;margin-bottom:.25rem;font-size:1rem}
.gh-grid span{font-size:.9rem;color:#56626e;line-height:1.45}
@media(max-width:600px){.gh-grid{grid-template-columns:1fr}}
</style>"""
BLOCK = MB + CSS + """<section class="gh">
<h2>Before you travel</h2>
<p class="gh-sub">The questions people actually ask us, answered properly &mdash; including the ones where the train beats a car.</p>
<ul class="gh-grid">""" + ''.join(
  f'<li><a href="{u}"><strong>{t}</strong><span>{d}</span></a></li>' for u,t,d in WINNERS
) + """</ul></section>"""

s=open(F,encoding='utf-8',errors='replace').read()
if UNDO:
    s=re.sub(MD+r'<meta name="description" content="[^"]*">','',s)
    s=re.sub(MB+r'<style>[\s\S]*?</section>','',s)
    if APPLY: open(F,'w',encoding='utf-8').write(s)
    print('reverted','APPLIED' if APPLY else 'DRY'); raise SystemExit

changes=[]
# 1. meta description
if re.search(r'<meta name="description"',s,re.I):
    changes.append('description already present - left alone')
else:
    h=re.search(r'</title>',s,re.I)
    s=s[:h.end()]+MD+f'<meta name="description" content="{DESC}">'+s[h.end():]
    changes.append(f'meta description added ({len(DESC)} chars)')
# 2. winners block before </main>
if MB in s:
    changes.append('content block already present')
else:
    m=re.search(r'</main>',s,re.I)
    if m:
        s=s[:m.start()]+BLOCK+s[m.start():]
        changes.append(f'"Before you travel" block added with {len(WINNERS)} proven pages')
    else:
        changes.append('!! no </main> - block NOT added')
if APPLY: open(F,'w',encoding='utf-8').write(s)
for c in changes: print('  -',c)
print('APPLIED' if APPLY else 'DRY RUN')
