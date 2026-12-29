"""Round 2 of the 16-seater removal: priced route lines, fleet cards and links.
Dry run by default; --apply backs up then writes. Run after fix18 --apply."""
import sys,os,re,tarfile,time
GO='--apply' in sys.argv
W={}
def rd(f):return open(f,encoding='utf-8').read()
def walk(root):
    for dp,_,fs in os.walk(root):
        for fn in fs:
            if fn.endswith('.html'):yield os.path.join(dp,fn)
def cutcard(s,anchor):
    i=s.find(anchor)
    if i<0:return s,0
    start=s.rfind('<div ',0,i)
    # widen to the outermost card opener: step back while previous tag is also an opening div immediately before
    while True:
        prev=s.rfind('<div ',0,start)
        between=s[prev+1:start] if prev>=0 else 'x<'
        if prev>=0 and '</div' not in between and between.count('<')<=1:
            start=prev
        else:break
    d=0;j=start
    for m in re.finditer(r'<div\b|</div>',s[start:]):
        d+=1 if m.group(0)[1]!='/' else -1
        if d==0:
            j=start+m.end();break
    return s[:start]+s[j:],1

RXS=[re.compile(r'<li><strong>Teams and parties of up to 16:</strong> 16-seater, £\d+</li>'),
     re.compile(r'<li><strong>Teams, wedding parties and school trips up to 16:</strong> 16-seater, £\d+</li>'),
     re.compile(r'<a href="/fleet/16-seater/">.*?</a>',re.S),
     re.compile(r'<a href="/vehicles/minibus/">.*?</a>',re.S),
     re.compile(r'<li[^>]*>&#10003; Mercedes Sprinter 16-seat[^<]*</li>')]
REPL=[('a 16-seat minibus, choose','a nine-seat minibus, choose'),
      ('Saloon, Executive, 8-seater and 16-seater','Saloon, Executive and 9-seater'),
      ('8 and 16 seaters for events and days out','9-seaters for events and days out'),
      ('<b>Minibus</b><span>16 passengers</span>','<b>Minibus</b><span>8 passengers</span>'),
      (' or a 16-seater. Fixed price','. Fixed price'),
      (' or a 16-seater',''),
      ('From two passengers to sixteen','From two passengers to eight'),
      ('to 16 passengers</b>','to 8 passengers</b>')]
for root in ['/docker/lutontaxitransfers/html','/docker/lutontaxi247/html']:
    c=0
    for f in walk(root):
        s=W.get(f) or rd(f);o=s
        for rx in RXS:s=rx.sub('',s)
        for a,b in REPL:s=s.replace(a,b)
        if 'Minibus 16-Seater' in s:
            s,ok=cutcard(s,'Minibus 16-Seater')
            print('card cut' if ok else 'CARD FAIL',f)
        if s!=o:W[f]=s;c+=1
    print(root.split('/')[-2],'changed',c)
print('total files',len(W))
for root in ['/docker/lutontaxitransfers/html','/docker/lutontaxi247/html']:
    n=0
    for f in walk(root):
        s=W.get(f) or rd(f)
        for m in re.finditer(r'.{60}16[- ]seat(?:er)?.{0,40}|.{40}16 (?:passengers|people).{0,30}',s):
            n+=1
            if n<8:print('LEFT',f.replace(root,''),'|',m.group(0)[-110:].replace('\n',' '))
    print('LEFTOVER',root.split('/')[-2],n)
if GO:
    with tarfile.open('/root/backups/b1229/fix19-%d.tgz'%time.time(),'w:gz') as z:
        for f in W:
            if os.path.exists(f):z.add(f)
    for f,h in W.items():open(f,'w',encoding='utf-8').write(h)
    print('BACKED UP AND WRITTEN',len(W))
