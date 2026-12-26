#!/usr/bin/env python3
"""Patch pass after reskin:
A) Fix exemplar breadcrumb residue on every reskinned page (last crumb -> this page's route).
B) Build GLT /taxi-luggage-calculator.html inside the native shell (FAQPage schema,
   conservative fleet logic, Book CTA with ?vehicle=&pax=&bags= params), sitemap + link.
--apply writes; default dry.
"""
import sys, os, re, glob, json, html as H

APPLY = '--apply' in sys.argv
RSK = '<!--reskin1225-->'

SITES = {
 'glt': dict(root='/docker/getlondontransfer/html', flat=True,
   exemplar='/docker/getlondontransfer/html/poplar-to-heathrow-taxi.html'),
 'hlt': dict(root='/docker/heathrowlicensedtaxis/html', flat=False,
   exemplar='/docker/heathrowlicensedtaxis/html/heathrow-taxi-prices/index.html'),
 'lt247': dict(root='/docker/lutontaxi247/html', flat=False,
   exemplar='/docker/lutontaxi247/html/24-hour-taxi-luton/index.html'),
 'ltt': dict(root='/docker/lutontaxitransfers/html', flat=False,
   exemplar='/docker/lutontaxitransfers/html/airports/index.html'),
 'gat': dict(root='/docker/gatwick-airporttaxis/site', flat=False,
   exemplar_candidates=['/docker/gatwick-airporttaxis/site/bromley-to-gatwick/index.html',
                        '/docker/gatwick-airporttaxis/site/fleet.html',
                        '/docker/gatwick-airporttaxis/site/index.html']),
}

def crumb_block(head):
    m = None
    for pat in [r'<(nav|ol|ul|div)\b[^>]*(?:breadcrumb|crumb)[^>]*>.*?</\1>',
                r'<nav\b[^>]*>.*?</nav>']:
        for mm in re.finditer(pat, head, re.S|re.I):
            m = mm  # take the last match before h1
    return m.group(0) if m else None

def last_label(block):
    segs = [s.strip() for s in re.findall(r'>([^<>]{2,60})<', block)]
    segs = [s for s in segs if re.search(r'[A-Za-z]', s) and 'home' != s.lower()]
    return segs[-1] if segs else None

def pretty(slug):
    return slug.replace('-', ' ').title().replace(' And ', ' and ').replace(' Upon ', ' upon ')

for site, S in SITES.items():
    ex_path = S.get('exemplar')
    if not ex_path:
        for c in S.get('exemplar_candidates', []):
            if os.path.exists(c): ex_path = c; break
    if not ex_path or not os.path.exists(ex_path):
        print(site, 'no exemplar'); continue
    ex = open(ex_path, encoding='utf-8', errors='replace').read()
    i = ex.find('<h1')
    head = ex[:i] if i > 0 else ex
    B = crumb_block(head)
    L = last_label(B) if B else None
    files = glob.glob(S['root'] + ('/*-to-*.html' if S['flat'] else '/*-to-*/index.html'))
    fixed = 0
    for f in files:
        txt = open(f, encoding='utf-8', errors='replace').read()
        if RSK not in txt: continue
        sl = os.path.basename(f)[:-5] if S['flat'] else os.path.basename(os.path.dirname(f))
        m = re.match(r'(.+?)-to-(.+?)(?:-taxi|-transfer)?$', sl)
        if not m: continue
        label = '%s to %s' % (pretty(m.group(1)), pretty(m.group(2)))
        changed = False
        if B and L and B in txt:
            txt = txt.replace(B, B.replace(L, H.escape(label)), 1); changed = True
        elif L and ('>%s<' % L) in txt.split(RSK)[0]:
            pre, post = txt.split(RSK, 1)
            pre = pre.replace('>%s<' % L, '>%s<' % H.escape(label))
            txt = pre + RSK + post; changed = True
        if changed:
            if APPLY: open(f, 'w', encoding='utf-8').write(txt)
            fixed += 1
    print('%s: crumb="%s" fixed=%d of %d' % (site, L, fixed, len(files)))

# ---- B: GLT luggage calculator page ----
G = SITES['glt']
ex = open(G['exemplar'], encoding='utf-8', errors='replace').read()
i = ex.find('<h1')
head = ex[:i]
tail_pos = -1
for pat in ['<footer', '<div class="max-clicks-cta', '<div class="glt-mobile-cta']:
    j = ex.rfind(pat)
    if j > i and (tail_pos < 0 or j < tail_pos): tail_pos = j
tail = ex[tail_pos:] if tail_pos > 0 else '</body></html>'

TITLE = 'Which Car Do I Need for My Luggage? Taxi Vehicle Calculator | Get London Transfer'
DESC = 'Free luggage calculator: enter passengers, suitcases and special items (pram, wheelchair, golf clubs, skis) and see the smallest taxi that fits - saloon, estate, MPV or minibus - with a fixed-fare quote.'
CANON = 'https://getlondontransfer.co.uk/taxi-luggage-calculator.html'
FAQ = [("How many suitcases fit in a saloon taxi?", "A saloon (Skoda Octavia or similar) takes up to 3 passengers with 2-3 large cases. If everyone has a large case plus hand luggage, step up to an estate."),
       ("Do I need an MPV for 4 people and 4 large cases?", "Yes. Four passengers with four 23kg cases is beyond a saloon or most estates - an MPV such as a VW Sharan or Mercedes V-Class carries it comfortably."),
       ("Can 6 people with luggage fit in a V-Class?", "Six passengers with a weekend bag each, yes. Six with full-size cases is borderline - an 8-seat Vito or minibus is the safe choice."),
       ("Do prams, wheelchairs, golf clubs or skis need a bigger car?", "Usually. Each counts as roughly one large case, and length matters for skis and clubs, so the calculator recommends an MPV or larger whenever one is included.")]
faqld = json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
    {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]})

h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % TITLE, head, count=1, flags=re.S)
h = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\g<1>' + DESC + r'\g<2>', h, count=1)
h = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\g<1>' + CANON + r'\g<2>', h, count=1)
def drop(m):
    return '' if ('FAQPage' in m.group(0) or 'BreadcrumbList' in m.group(0)) else m.group(0)
h = re.sub(r'<script type="application/ld\+json">.*?</script>', drop, h, flags=re.S)
h = h.replace('</head>', '<script type="application/ld+json">%s</script></head>' % faqld, 1)
B = crumb_block(head); L = last_label(B) if B else None
if B and L: h = h.replace(B, B.replace(L, 'Luggage Calculator'), 1)

fh = ''.join('<details style="background:#122438;border-radius:10px;margin:.45rem 0;padding:.55rem .9rem"><summary style="cursor:pointer;font-weight:700">%s</summary><p>%s</p></details>' % (H.escape(q), H.escape(a)) for q, a in FAQ)

CONTENT = """<!--lugcalcpage1226--><div style="max-width:760px;margin:0 auto;padding:1.3rem;line-height:1.55">
<h1 style="color:#fff;font-size:1.55rem">Which car do I need for my luggage?</h1>
<p style="color:#b9c6dd">Enter your party and bags. We pick the smallest vehicle that genuinely fits &mdash; rule of thumb: <b>1 large suitcase &asymp; 1 passenger seat</b>. When in doubt we recommend one class up, so your driver never turns up too small.</p>
<div style="display:flex;gap:1rem;flex-wrap:wrap;margin:.75rem 0">
<label style="display:flex;flex-direction:column;font-size:.9rem;flex:1;min-width:130px;color:#ead9ae">Passengers<input type="number" id="lgp" min="1" max="16" value="2" style="padding:.55rem;font-size:1rem;border:1px solid #d4a259;border-radius:8px;background:#101426;color:#fff"></label>
<label style="display:flex;flex-direction:column;font-size:.9rem;flex:1;min-width:130px;color:#ead9ae">Large suitcases (23kg+)<input type="number" id="lgl" min="0" max="16" value="2" style="padding:.55rem;font-size:1rem;border:1px solid #d4a259;border-radius:8px;background:#101426;color:#fff"></label>
<label style="display:flex;flex-direction:column;font-size:.9rem;flex:1;min-width:130px;color:#ead9ae">Cabin / hand bags<input type="number" id="lgc" min="0" max="16" value="2" style="padding:.55rem;font-size:1rem;border:1px solid #d4a259;border-radius:8px;background:#101426;color:#fff"></label>
</div>
<fieldset style="border:1px dashed #d4a259;border-radius:10px;padding:.75rem 1rem;margin:1rem 0;color:#ead9ae"><legend style="font-weight:700;padding:0 .3rem">Special items</legend>
<div style="display:flex;gap:1rem;flex-wrap:wrap">
<label><input type="checkbox" id="lgpram"> Pram / pushchair</label>
<label><input type="checkbox" id="lgwc"> Folded wheelchair</label>
<label><input type="checkbox" id="lggolf"> Golf clubs</label>
<label><input type="checkbox" id="lgski"> Skis / snowboard</label>
</div></fieldset>
<button id="lgcalc" style="background:#d4a259;color:#101418;border:0;padding:.75rem 1.5rem;font-size:1rem;border-radius:999px;font-weight:800;cursor:pointer">Which car do I need?</button>
<div id="lgres" role="status" aria-live="polite" style="display:none;margin-top:1.2rem;padding:1rem 1.2rem;border-radius:12px;background:#101426;border:1px solid #d4a259"></div>
<h2 style="color:#d4a259;font-size:1.12rem;margin-top:1.6rem">Good to know</h2>%s
<p style="font-size:.82rem;color:#9fb0c8">Real boots vary by model, so treat the result as a guide and confirm special items when you book &mdash; wheelchairs and prams travel free with us.</p>
</div>
<script>
(function(){var F=[
{k:"saloon",n:"Saloon",m:"Skoda Octavia / Toyota Prius",s:3,c:3,note:"Cheapest option. Best for 1-2 people with 2-3 cases."},
{k:"estate",n:"Estate",m:"Skoda Superb Estate / VW Passat Estate",s:4,c:4,note:"Long boot - the step up when every seat has a large case."},
{k:"mpv",n:"MPV (people carrier)",m:"VW Sharan / Mercedes V-Class",s:6,c:6,note:"The standard family-and-luggage choice for airport runs."},
{k:"largempv",n:"Large MPV / Van",m:"Mercedes Vito / V-Class long",s:8,c:8,note:"6-8 people with full luggage, together in one car."},
{k:"minibus",n:"Minibus",m:"Mercedes Sprinter 8-9 seat",s:9,c:9,note:"The realistic option for 6+ people with full cases."},
{k:"minibus16",n:"16-seat Minibus",m:"Mercedes Sprinter 16-seat",s:16,c:16,note:"Big groups - or ask us to split you across two cars."}];
function g(i){return document.getElementById(i)}function n(i){return Math.max(0,parseInt(g(i).value||"0",10))}
g("lgcalc").addEventListener("click",function(){
var p=Math.max(1,n("lgp")),l=n("lgl"),c=n("lgc");
var sp=["lgpram","lgwc","lggolf","lgski"].filter(function(i){return g(i).checked});
var eq=l+c*0.4+sp.length;var mi=sp.length?2:0;var pick=null;
for(var i=0;i<F.length;i++){if(i>=mi&&F[i].s>=p&&F[i].c>=eq){pick=F[i];break}}
var over=false;if(!pick){pick=F[F.length-1];over=Math.max(p,eq)>pick.s}
var msg="<h2 style=\\"margin:.2rem 0 .5rem;color:#d4a259\\">Recommended: "+pick.n+"</h2>"+
"<p><b>Example models:</b> "+pick.m+"</p><p>"+pick.note+"</p>"+
"<p style=\\"font-size:.85rem;color:#9fb0c8\\">Your party: "+p+" passenger(s), "+l+" large case(s), "+c+" cabin bag(s)"+(sp.length?", plus special items":"")+".</p>";
if(sp.length)msg+="<p style=\\"font-size:.85rem;color:#9fb0c8\\">Special items included - an MPV or larger keeps everything inside the car.</p>";
if(over)msg+="<p style=\\"font-size:.85rem;color:#ffd8a8\\"><b>Heads-up:</b> that is beyond one vehicle - we will quote two cars.</p>";
msg+="<p style=\\"margin-top:.8rem\\"><a href=\\"/booking.html?vehicle="+pick.k+"&pax="+p+"&bags="+l+"\\" style=\\"display:inline-block;padding:.7rem 1.4rem;border-radius:999px;background:#d4a259;color:#101418;font-weight:800;text-decoration:none\\">Book this vehicle - fixed price</a></p>";
var e=g("lgres");e.innerHTML=msg;e.style.display="block";});})();
</script>""" % fh

page = h + RSK + CONTENT + tail
dest = '/docker/getlondontransfer/html/taxi-luggage-calculator.html'
exists = os.path.exists(dest)
if APPLY:
    open(dest, 'w', encoding='utf-8').write(page)
    sm = '/docker/getlondontransfer/html/sitemap.xml'
    s = open(sm, encoding='utf-8').read()
    if CANON not in s:
        s = s.replace('</urlset>', '<url><loc>%s</loc></url>\n</urlset>' % CANON)
        open(sm, 'w', encoding='utf-8').write(s)
    aw = '/docker/getlondontransfer/html/areas-we-cover.html'
    if os.path.exists(aw):
        t = open(aw, encoding='utf-8', errors='replace').read()
        if 'taxi-luggage-calculator' not in t and '</body>' in t:
            t = t.replace('</body>', '<p style="max-width:900px;margin:1rem auto;text-align:center"><a href="/taxi-luggage-calculator.html" style="color:#d4a259;font-weight:700">Not sure which car fits your luggage? Try the 10-second calculator \u2192</a></p></body>', 1)
            open(aw, 'w', encoding='utf-8').write(t)
print('lugcalc page %s (existed=%s)' % ('written' if APPLY else 'ready', exists))
print('PATCH1226', 'APPLIED' if APPLY else 'DRY')
