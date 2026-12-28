#!/usr/bin/env python3
"""Scan GLT route pages for East London <-> airport fares by vehicle tier."""
import os,re,json
ROOT='/docker/getlondontransfer/html'
AREAS=['newham','tower-hamlets','hackney','waltham-forest','redbridge','barking-and-dagenham','havering','ilford','romford','stratford','walthamstow','chingford','woodford']
AIR=[('heathrow','Heathrow',['heathrow-airport','heathrow']),
     ('gatwick','Gatwick',['gatwick-airport','gatwick']),
     ('stansted','Stansted',['stansted-airport','stansted']),
     ('luton','Luton Airport',['luton-airport']),
     ('london-city','London City Airport',['london-city-airport']),
     ('southend','Southend Airport',['southend-airport'])]
ROW=re.compile(r'<tr>\s*<td[^>]*>\s*([A-Za-z][^<]{0,40}?)\s*</td>\s*<td[^>]*>([^<]{0,120})</td>\s*<td[^>]*>\s*(?:<b>)?\s*(?:from\s*)?(?:&pound;|\u00a3)\s*(\d+)',re.I)
def tiers(p):
    try: s=open(p,encoding='utf-8',errors='replace').read()
    except Exception: return {}
    return {m.group(1).strip():{'d':m.group(2).strip(),'p':int(m.group(3))} for m in ROW.finditer(s)}
out={}
for a in AREAS:
    out[a]={}
    for key,name,slugs in AIR:
        e={'name':name}
        for d,fmt in (('out','%s-to-%s-taxi.html'),('in','%s-to-%s-taxi.html')):
            for sl in slugs:
                f=fmt%((a,sl) if d=='out' else (sl,a))
                p=os.path.join(ROOT,f)
                if os.path.exists(p):
                    t=tiers(p)
                    if t: e[d]={'file':f,'tiers':t}; break
        if 'out' in e or 'in' in e: out[a][key]=e
json.dump(out,open('/root/px/gltmpv-scan.json','w'))
print('AREA'.ljust(21),' '.join(k[:4].ljust(9) for k,_,_ in AIR))
miss=[]
for a in AREAS:
    row=[]
    for key,_,_ in AIR:
        e=out[a].get(key,{})
        o=e.get('out',{}).get('tiers',{}).get('MPV',{}).get('p')
        i=e.get('in',{}).get('tiers',{}).get('MPV',{}).get('p')
        row.append(f"{o or '-'}/{i or '-'}".ljust(9))
        if not o: miss.append(f'{a}->{key}')
        if not i: miss.append(f'{key}->{a}')
    print(a.ljust(21),' '.join(row))
print('MISSING',len(miss)); print(' '.join(miss[:40]))
s=[t for a in out.values() for e in a.values() if 'out' in e and 'in' in e
   for t in [(e['out']['tiers'].get('MPV',{}).get('p'),e['in']['tiers'].get('MPV',{}).get('p'))] if t[0] and t[1]]
print('pairs both ways',len(s),'symmetric',sum(1 for x,y in s if x==y))
