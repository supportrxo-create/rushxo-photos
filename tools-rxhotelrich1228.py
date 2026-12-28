#!/usr/bin/env python3
"""Enrich rushxo airport<->hotel-district pages for inbound visitors. [--apply]"""
import os,re,sys,json,html,glob
ROOT='/var/www/rushxo.co.uk'; APPLY='--apply' in sys.argv; M='<!--rxhotel1228-->'
DIS=json.load(open('/root/px/rxhotels1228.json'))
APS=json.load(open('/root/px/rxairports1228.json'))
AN={'heathrow':'Heathrow','gatwick':'Gatwick','stansted':'Stansted',
    'luton':'Luton Airport','london-city':'London City Airport'}
DN={'mayfair':'Mayfair','knightsbridge':'Knightsbridge','kensington':'Kensington',
 'westminster':'Westminster','victoria':'Victoria','paddington':'Paddington',
 'bloomsbury':'Bloomsbury','covent-garden':'Covent Garden','kings-cross':"King's Cross",
 'marble-arch':'Marble Arch','earls-court':"Earl's Court",'south-bank':'South Bank',
 'tower-hill':'Tower Hill','shoreditch':'Shoreditch','canary-wharf':'Canary Wharf'}
def esc(t): return html.escape(t.strip(),quote=False)
def fix(t,an):
    """Point any airport mention at this page's airport."""
    return re.sub(r'\b(Heathrow|Gatwick|Stansted|Luton Airport|Luton|London City Airport|London City)\b',
                  an.replace('&','and'),t)
def sec(ap,dis,arriving):
    a=APS.get(ap,{}); d=DIS.get(dis,{}); an=AN[ap]; dn=DN[dis]
    if not d: return None
    b=[M,'<section class="s rxh" id="rxhotel1228">']
    if arriving:
        if d.get('arrive'): b.append(f'<h2>Arriving at {esc(an)} and heading to {esc(dn)}</h2><p>{esc(fix(d["arrive"],an))}</p>')
        if a.get('arrivals'): b.append(f'<h3>{esc(an)} arrivals</h3><p>{esc(a["arrivals"])}</p>')
        if a.get('terminals'): b.append(f'<h3>Which terminal</h3><p>{esc(a["terminals"])}</p>')
    else:
        if d.get('depart'): b.append(f'<h2>Leaving your {esc(dn)} hotel for {esc(an)}</h2><p>{esc(fix(d["depart"],an))}</p>')
        if a.get('terminals'): b.append(f'<h3>Checking your terminal before you go</h3><p>{esc(a["terminals"])}</p>')
    if d.get('about'): b.append(f'<h3>About {esc(dn)}</h3><p>{esc(d["about"])}</p>')
    lm=[x for x in d.get('landmarks',[]) if x]
    if lm: b.append(f'<h3>Near {esc(dn)}</h3><ul>'+''.join(f'<li>{esc(x)}</li>' for x in lm)+'</ul>')
    tp=[x for x in d.get('tips',[]) if x]
    # rotate tips so the two airports of one district do not match
    if tp:
        k=0 if ap=='heathrow' else 1 if ap=='gatwick' else 2
        tp=tp[k:]+tp[:k]
        if a.get('tip'): tp=tp+[a['tip']]
        b.append('<h3>Before you travel</h3><ul>'+''.join(f'<li>{esc(fix(x,an))}</li>' for x in tp)+'</ul>')
    fq=[q for q in d.get('faqs',[]) if len(q)==2]
    if fq:
        if arriving: fq=fq[:2]
        else: fq=fq[1:]
        if fq: b.append(f'<h3>Visitor questions</h3>'+''.join(
            f'<h4>{esc(fix(q,an))}</h4><p>{esc(fix(x,an))}</p>' for q,x in fq))
    b.append('</section>')
    return ''.join(b)
done=skip=0
for p in sorted(glob.glob(os.path.join(ROOT,'*hotels*taxi*.html'))):
    f=os.path.basename(p)
    m=re.match(r'^([a-z-]+)-to-([a-z-]+)-hotels-taxi\.html$',f)
    if m: ap,dis,arr=m.group(1),m.group(2),True
    else:
        m=re.match(r'^([a-z-]+)-hotels-to-([a-z-]+)-taxi\.html$',f)
        if not m: skip+=1; continue
        dis,ap,arr=m.group(1),m.group(2),False
    if ap not in AN or dis not in DN: skip+=1; continue
    s=open(p,encoding='utf-8',errors='replace').read()
    blk=sec(ap,dis,arr)
    if not blk: skip+=1; continue
    if M in s:
        s2=re.sub(re.escape(M)+r'<section class="s rxh".*?</section>',lambda _:blk,s,count=1,flags=re.S)
    else:
        i=s.find('<h2>More from Rushxo')
        if i<0: i=s.find('</main>')
        if i<0: skip+=1; continue
        j=s.rfind('<section',0,i)
        if j<0: j=i
        s2=s[:j]+blk+s[j:]
    if s2!=s:
        done+=1
        if APPLY: open(p,'w',encoding='utf-8').write(s2)
print('enriched',done,'skipped',skip,'APPLIED' if APPLY else 'DRY')
