"""Spelled-out passenger-count mop-up. Dry run; --apply backs up then writes."""
import sys,os,re,tarfile,time
GO='--apply' in sys.argv
W={}
def rd(f):return open(f,encoding='utf-8').read()
ROOTS=['/docker/getlondontransfer/html','/var/www/woodfordchauffeurcars.co.uk',
 '/docker/heathrowlicensedtaxis/html','/docker/gatwick-airporttaxis/site',
 '/docker/airporttaxihire/site','/var/www/rushxo.co.uk','/docker/banburytaxis/site',
 '/docker/taxionthego/html','/docker/lutontaxi247/html','/docker/lutontaxitransfers/html']
def walk(root):
    for dp,_,fs in os.walk(root):
        if 'getlondontransfer-booking' in dp or 'taxionthego-booking' in dp:continue
        for fn in fs:
            if fn.endswith('.html'):yield os.path.join(dp,fn)
R=[('it. Sixteen people with festival kit','it. Eight people with festival kit'),
('<p>Sixteen passengers.</p>','<p>Eight passengers, plus the driver.</p>'),
('"text":"Sixteen passengers."','"text":"Eight passengers, plus the driver."'),
('<p>Up to sixteen passengers.</p>','<p>Up to eight passengers.</p>'),
('Split across eight or sixteen people','Split across eight people'),
('groups of eight to sixteen passengers','groups of up to eight passengers')]
ROWRX=re.compile(r'<tr><td>\U0001F68C 16-passenger minibus</td>.*?</tr>',re.S)
ANCH='A Ford Transit minibus for up to sixteen passengers'
def cutanchor(s):
    i=s.find(ANCH)
    if i<0:return s
    a=s.rfind('<a ',0,i);b=s.index('</a>',i)+4
    return s[:a]+s[b:]
for root in ROOTS:
    c=0
    for f in walk(root):
        s=W.get(f) or rd(f);o=s
        for a,b in R:s=s.replace(a,b)
        s=ROWRX.sub('',s)
        if ANCH in s:s=cutanchor(s);print('card cut',f)
        if s!=o:W[f]=s;c+=1
    if c:print(root.split('/')[-2],'changed',c)
print('total files',len(W))
if GO:
    with tarfile.open('/root/backups/b1229/fix24-%d.tgz'%time.time(),'w:gz') as z:
        for f in W:
            if os.path.exists(f):z.add(f)
    for f,h in W.items():open(f,'w',encoding='utf-8').write(h)
    print('BACKED UP AND WRITTEN',len(W))
