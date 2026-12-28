#!/usr/bin/env python3
"""Enrich rushxo's existing Stansted/Luton/City <-> district pages for inbound visitors. [--apply]"""
import os,re,sys,json,html
ROOT='/var/www/rushxo.co.uk'; APPLY='--apply' in sys.argv; M='<!--rxdist1228-->'
DIS=json.load(open('/root/px/rxhotels1228.json'))
APS=json.load(open('/root/px/rxairports1228.json'))
AN={'stansted':'Stansted','luton':'Luton Airport','london-city':'London City Airport'}
AK={'stansted':'stansted','luton':'luton','london-city':'london-city'}
DN={'mayfair':'Mayfair','knightsbridge':'Knightsbridge','kensington':'Kensington','westminster':'Westminster',
 'victoria':'Victoria','paddington':'Paddington','bloomsbury':'Bloomsbury','covent-garden':'Covent Garden',
 'kings-cross':"King's Cross",'marble-arch':'Marble Arch','earls-court':"Earl's Court",'south-bank':'South Bank',
 'tower-hill':'Tower Hill','shoreditch':'Shoreditch','canary-wharf':'Canary Wharf'}
def esc(t): return html.escape(str(t).strip(),quote=False)
def fix(t,an): return re.sub(r'\b(Heathrow|Gatwick|Stansted|Luton Airport|Luton|London City Airport|London City)\b',an,t)
def sec(ap,dis,arriving):
    a=APS.get(AK[ap],{}); d=DIS.get(dis,{}); an=AN[ap]; dn=DN[dis]
    if not d: return None
    b=[M,'<section class="s rxd" id="rxdist1228">']
    # district-led framing, deliberately different from the hotel pages
    lm=[x for x in d.get('landmarks',[]) if x]
    if arriving:
        b.append(f'<h2>Landing at {esc(an)} for {esc(dn)}</h2>')
        if a.get('arrivals'): b.append(f'<p>{esc(a["arrivals"])}</p>')
        if a.get('terminals'): b.append(f'<h3>Terminals</h3><p>{esc(a["terminals"])}</p>')
    else:
        b.append(f'<h2>Leaving {esc(dn)} for {esc(an)}</h2>')
        if d.get('depart'): b.append(f'<p>{esc(fix(d["depart"],an))}</p>')
        if a.get('terminals'): b.append(f'<h3>Terminals</h3><p>{esc(a["terminals"])}</p>')
    if d.get('about'): b.append(f'<h3>{esc(dn)} in brief</h3><p>{esc(d["about"])}</p>')
    if lm: b.append(f'<h3>What is nearby</h3><ul>'+''.join(f'<li>{esc(x)}</li>' for x in lm)+'</ul>')
    tp=[x for x in d.get('tips',[]) if x]
    if tp:
        k=list(AN).index(ap)%len(tp); tp=tp[k:]+tp[:k]
        if a.get('tip'): tp=tp+[a['tip']]
        b.append('<h3>Worth knowing</h3><ul>'+''.join(f'<li>{esc(fix(x,an))}</li>' for x in tp)+'</ul>')
    fq=[q for q in d.get('faqs',[]) if len(q)==2]
    fq=fq[-1:] if arriving else fq[:1]
    if fq: b.append('<h3>Visitor question</h3>'+''.join(f'<h4>{esc(fix(q,an))}</h4><p>{esc(fix(x,an))}</p>' for q,x in fq))
    b.append('</section>')
    return ''.join(b)
done=0; missing=0
for ap in AN:
    for dis in DN:
        for f,arr in ((f'{ap}-to-{dis}-taxi.html',True),(f'{dis}-to-{ap}-taxi.html',False)):
            p=os.path.join(ROOT,f)
            if not os.path.exists(p): missing+=1; continue
            s=open(p,encoding='utf-8',errors='replace').read()
            blk=sec(ap,dis,arr)
            if not blk: continue
            if M in s:
                s2=re.sub(re.escape(M)+r'<section class="s rxd".*?</section>',lambda _:blk,s,count=1,flags=re.S)
            else:
                i=s.find('<h2>More from Rushxo')
                if i<0: i=s.find('</main>')
                if i<0: missing+=1; continue
                j=s.rfind('<section',0,i)
                if j<0: j=i
                s2=s[:j]+blk+s[j:]
            if s2!=s:
                done+=1
                if APPLY: open(p,'w',encoding='utf-8').write(s2)
print('district pages enriched',done,'not found',missing,'APPLIED' if APPLY else 'DRY')
