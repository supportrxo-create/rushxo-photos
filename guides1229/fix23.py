"""Fleet purge: generic ordered normalisation across all roots.
Protects image filenames. Dry run by default; --apply backs up then writes."""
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
P='\x01PROT\x01'
PROTECT=['16-seater.jpg']
R=[('16-seater-minibus-gatwick.html','airport-transfers.html'),
('16-seat minibuses, 24-seat midi coaches','9-seat minibuses'),
('16-seat minibuses, 24-seat midi coach','9-seat minibuses'),
('8- and 16-seater minibuses','9-seater minibuses'),
('8- and 16-seaters','9-seaters'),
('8 &amp; 16-seat vehicles','9-seat vehicles'),
('between 9 and 16 passengers','up to 8 passengers'),
('Anything carrying more than 16 passengers is a bus or coach','Anything larger is a bus or coach'),
('9\u201316 passengers','up to 8 passengers'),
('9-16 passengers','up to 8 passengers'),
('9\u201316</td>','up to 8</td>'),
('<td>9\u201316<','<td>up to 8<'),
('6&ndash;16 are exactly','6&ndash;8 are exactly'),
('16 seats + luggage','9 seats + luggage'),
('the cramped twelve-seater school bus','the cramped school minibus'),
('sixteen-seater','nine-seater'),
('sixteen seater','nine seater'),
('sixteen-seat','nine-seat'),
('sixteen seat','nine seat'),
('16-seat minibus','9-seat minibus'),
('16-seater','9-seater'),
('16 seaters','9 seaters'),
('16 seater','9 seater'),
('16-seat','9-seat')]
for root in ROOTS:
    c=0
    for f in walk(root):
        s=W.get(f) or rd(f);o=s
        for i,t in enumerate(PROTECT):s=s.replace(t,P+str(i))
        for a,b in R:s=s.replace(a,b)
        for i,t in enumerate(PROTECT):s=s.replace(P+str(i),t)
        if s!=o:W[f]=s;c+=1
    if c:print(root.split('/')[-2],'changed',c)
print('total files',len(W))
if GO:
    with tarfile.open('/root/backups/b1229/fix23-%d.tgz'%time.time(),'w:gz') as z:
        for f in W:
            if os.path.exists(f):z.add(f)
    for f,h in W.items():open(f,'w',encoding='utf-8').write(h)
    print('BACKED UP AND WRITTEN',len(W))
