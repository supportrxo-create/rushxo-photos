#!/usr/bin/env python3
"""Append verified nearby settlements to the existing areaServed array in
banburytaxis LocalBusiness schema. Idempotent, reversible. [--apply] [--undo]"""
import os,re,sys,json,glob
APPLY='--apply' in sys.argv; UNDO='--undo' in sys.argv
R='/docker/banburytaxis/site'
V=["Adderbury","Bloxham","Cropredy","Middleton Cheney","Kings Sutton","Wroxton",
   "Chipping Warden","Fenny Compton","Shenington","Sibford Gower","Upper Tysoe",
   "Edge Hill","Farnborough","Claydon"]
ADD=','.join(json.dumps({"@type":"Place","name":v}) for v in V)
TAG='"banarea1228":true'
files=[f for f in glob.glob(R+'/**/*.html',recursive=True)
       if '/bak' not in f and '.bak' not in f and '/backups' not in f]
n=0
for f in files:
    s=open(f,encoding='utf-8',errors='replace').read()
    if UNDO:
        if TAG not in s: continue
        s2=s.replace(','+ADD+',{'+TAG[1:-5]+'":true}','')
        s2=re.sub(r',\{"banarea1228":true\}','',s2)
        s2=s2.replace(','+ADD,'')
        if APPLY: open(f,'w',encoding='utf-8').write(s2)
        n+=1; continue
    if TAG in s: continue
    m=re.search(r'("areaServed"\s*:\s*\[)([\s\S]*?)(\])',s)
    if not m: continue
    s2=s[:m.end(2)]+','+ADD+',{'+TAG+'}'+s[m.end(2):]
    # validate every JSON-LD block still parses
    ok=True
    for blk in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>',s2):
        try: json.loads(blk)
        except Exception: ok=False; break
    if not ok: print('  SKIP (would break JSON):',os.path.relpath(f,R)); continue
    if APPLY: open(f,'w',encoding='utf-8').write(s2)
    n+=1
print(('reverted ' if UNDO else 'areaServed widened on ')+str(n)+' pages',
      'APPLIED' if APPLY else 'DRY')
