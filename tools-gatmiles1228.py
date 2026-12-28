#!/usr/bin/env python3
"""Decode rxfw-miles.json and emit real road miles from LGW."""
import json,base64,struct,sys
d=json.load(open('/docker/getlondontransfer/html/rxfw-miles.json'))
ids=d['ids']; n=d['n']; raw=base64.b64decode(d['d'])
print('ids',n,'bytes',len(raw),'expect_tri',n*(n-1)//2*2,'expect_full',n*n*2)
vals=struct.unpack('<%dH'%(len(raw)//2),raw[:len(raw)//2*2])
tri = len(vals)==n*(n-1)//2
print('upper-triangle' if tri else 'other', 'nvals',len(vals))
M={}
if tri:
    k=0
    for i in range(n):
        for j in range(i+1,n):
            M[(i,j)]=M[(j,i)]=vals[k]; k+=1
else:
    for i in range(n):
        for j in range(n): M[(i,j)]=vals[i*n+j]
g=ids.index('lgw')
def raw_at(a,b): return M.get((ids.index(a),ids.index(b)))
# sanity: known road distances
for a,b,exp in [('lgw','lhr',45),('lgw','vic',29),('lgw','brighton',29),('lhr','vic',17),('lgw','ltn',70)]:
    v=raw_at(a,b)
    print(f'  {a}->{b} raw={v}  /10={v/10 if v else 0:.1f}  /100={v/100 if v else 0:.2f}  (real~{exp}mi)')
