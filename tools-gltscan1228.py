#!/usr/bin/env python3
"""Scan GLT route pages for East London <-> airport fares by vehicle tier."""
import os,re,json,glob
ROOT='/docker/getlondontransfer/html'
AREAS=['newham','tower-hamlets','hackney','waltham-forest','redbridge','barking-and-dagenham','havering','ilford','romford','stratford','walthamstow','chingford','woodford']
AIR={'heathrow':'Heathrow','gatwick':'Gatwick','stansted':'Stansted','luton-airport':'Luton Airport','london-city-airport':'London City Airport','southend-airport':'Southend Airport'}
ROW=re.compile(r'<tr><td>([^<]{1,40})</td><td>([^<]{0,90})</td><td><b>&pound;?£?(\d+)</b>',re.I)
def tiers(p):
    try:s=open(p,encoding='utf-8',errors='replace').read()
    except:return {}
    return {m.group(1).strip():{'desc':m.group(2).strip(),'p':int(m.group(3))} for m in ROW.finditer(s)}
out={}
for a in AREAS:
    out[a]={}
    for ak,an in AIR.items():
        for d,f in (('out',f'{a}-to-{ak}-taxi.html'),('in',f'{ak}-to-{a}-taxi.html')):
            p=os.path.join(ROOT,f)
            if os.path.exists(p):
                t=tiers(p)
                if t: out[a].setdefault(ak,{})[d]=t
json.dump(out,open('/root/px/gltmpv-scan.json','w'))
n=sum(len(v) for v in out.values())
print('areas',len(out),'area-airport pairs with data',n)
for a in AREAS:
    got=[]
    for ak in AIR:
        d=out[a].get(ak,{})
        o=d.get('out',{}).get('MPV',{}).get('p');i=d.get('in',{}).get('MPV',{}).get('p')
        got.append(f"{ak[:4]}:{o or '-'}/{i or '-'}")
    print(a.ljust(22),' '.join(got))
