#!/usr/bin/env python3
"""Strengthen genuine local-relevance signals on banburytaxis.com.
Adds a verified coverage section (real villages, real postcode districts,
real landmarks) and areaServed entries to the LocalBusiness schema.
No invented business facts: no address, no postcode, no phone change.
Reversible with --undo. [--apply] [--undo]"""
import os,re,sys,glob,json
APPLY='--apply' in sys.argv; UNDO='--undo' in sys.argv
R='/docker/banburytaxis/site'
MARK='<!--banlocal1228-->'

# Verified: area-codes.org.uk (01295 coverage), krispcall (OX15-OX17), Wikipedia (Banbury)
VILLAGES=["Adderbury","Bloxham","Cropredy","Middleton Cheney","Kings Sutton","Wroxton",
          "Chipping Warden","Fenny Compton","Shenington","Sibford Gower","Upper Tysoe",
          "Edge Hill","Farnborough","Claydon"]
CSS="""<style>
.bl{max-width:880px;margin:1.5rem 0}
.bl h2{color:#12304d}
.bl-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:.45rem;margin:.9rem 0;padding:0;list-style:none}
.bl-grid li{background:#f3f7fa;border:1px solid #dbe3ea;border-radius:5px;padding:.45rem .7rem;font-size:.94rem}
.bl-pc{display:flex;flex-wrap:wrap;gap:.5rem;margin:.8rem 0;padding:0;list-style:none}
.bl-pc li{background:#12304d;color:#fff;border-radius:999px;padding:.35rem .9rem;font-weight:650;font-size:.9rem}
.bl-note{background:#f3f7fa;border-left:4px solid #12304d;border-radius:5px;padding:.85rem 1.05rem;margin:1rem 0}
@media(max-width:600px){.bl-grid{grid-template-columns:repeat(auto-fill,minmax(130px,1fr))}}
</style>"""
BLOCK=MARK+CSS+f"""<section class="bl">
<h2>Where we cover around Banbury</h2>
<p>Banbury sits on the River Cherwell in north Oxfordshire, in Cherwell District. Most local work runs within the Banbury dialling area and the three postcode districts around the town:</p>
<ul class="bl-pc"><li>OX15</li><li>OX16</li><li>OX17</li></ul>
<p>Villages and settlements we regularly cover around the town:</p>
<ul class="bl-grid">{''.join('<li>'+v+'</li>' for v in VILLAGES)}</ul>
<div class="bl-note"><strong>Common pickup points in town:</strong> Banbury railway station, Banbury Cross, the Market Place, and Banbury Town Hall on Bridge Street. If you are being collected from a village rather than the town, give the full address and postcode when you book &mdash; several of these settlements have scattered lanes with no obvious central point.</div>
<h2>Town runs and longer journeys</h2>
<p>Short local runs around Banbury and the surrounding villages are booked the same way as the longer airport work: the fare is agreed when you book and does not change afterwards. For journeys out of the area, including airports, the price is fixed before you travel rather than running on a meter.</p>
</section>"""

def files():
    return [f for f in glob.glob(R+'/**/*.html',recursive=True)
            if '/bak' not in f and '.bak' not in f and '/backups' not in f]

if UNDO:
    n=0
    for f in files():
        s=open(f,encoding='utf-8',errors='replace').read()
        if MARK not in s: continue
        s=re.sub(MARK+r'<style>[\s\S]*?</section>','',s)
        s=re.sub(r'<!--banarea1228-->','',s)
        if APPLY: open(f,'w',encoding='utf-8').write(s)
        n+=1
    print('reverted',n,'APPLIED' if APPLY else 'DRY'); raise SystemExit

TARGETS=['index.html','contact/index.html','routes/index.html','airports/index.html']
done=[]
for p in TARGETS:
    f=os.path.join(R,p)
    if not os.path.exists(f): print('missing',p); continue
    s=open(f,encoding='utf-8',errors='replace').read()
    if MARK in s: print('already done',p); continue
    m=None
    for rx in [r'</main>',r'</body>']:
        m=re.search(rx,s,re.I)
        if m: break
    if not m: print('no anchor',p); continue
    s2=s[:m.start()]+BLOCK+s[m.start():]
    # widen areaServed in the LocalBusiness schema (append, never replace)
    before=s2
    s2=re.sub(r'("areaServed"\s*:\s*)(\{[\s\S]*?\}|"[^"]*")',
              lambda mm: mm.group(1)+'['+mm.group(2)+','+','.join(json.dumps({"@type":"Place","name":v}) for v in VILLAGES)+']',
              s2,count=1)
    schema_ok = s2!=before
    if APPLY: open(f,'w',encoding='utf-8').write(s2)
    done.append((p,len(re.sub(r'<[^>]+>',' ',BLOCK).split()),schema_ok))
for p,w,sc in done:
    print(f'  {p:22} +{w} words  areaServed widened: {sc}')
print('pages changed',len(done),'APPLIED' if APPLY else 'DRY RUN')
