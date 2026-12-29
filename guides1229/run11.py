"""Gatwick site: remove the scroll-reveal hiding that leaves sections invisible.
Replaces the .rv hidden-state rule with an always-visible rule on every page.
Byte-safe; dry run by default; --apply backs up then writes."""
import os,sys,tarfile,time
ROOT='/docker/gatwick-airporttaxis/site/'
OLD=[b'.rv{opacity:0;transform:translateY(26px);transition:opacity .7s,transform .7s}',
     b'.rv{opacity:0;transform:translateY(26px);transition:opacity.7s,transform.7s}']
NEW=b'.rv{opacity:1;transform:none}'
files=[]
for dp,dn,fn in os.walk(ROOT):
    dn[:]=[d for d in dn if 'bak' not in d.lower()]
    for f in fn:
        if f.endswith('.html'):files.append(os.path.join(dp,f))
W={};hits=0
for f in files:
    d=open(f,'rb').read();o=d
    for old in OLD:
        if old in d:d=d.replace(old,NEW)
    if d!=o:W[f]=d;hits+=1
print('html files',len(files),'| pages to fix',hits)
for f in list(W)[:3]:print('  sample:',f[len(ROOT):])
if '--apply' in sys.argv and W:
    with tarfile.open('/root/backups/b1229/gat-rv-%d.tgz'%time.time(),'w:gz') as z:
        for f in W:z.add(f)
    for f,d in W.items():open(f,'wb').write(d)
    print('BACKED UP AND WRITTEN',len(W))
