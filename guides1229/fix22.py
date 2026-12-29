"""Fleet purge, final stragglers. Dry run by default; --apply backs up then writes."""
import sys,os,re,tarfile,time
GO='--apply' in sys.argv
W={}
def rd(f):return open(f,encoding='utf-8').read()
def walk(root):
    for dp,_,fs in os.walk(root):
        if 'getlondontransfer-booking' in dp:continue
        for fn in fs:
            if fn.endswith('.html'):yield os.path.join(dp,fn)
def cutrow(s,anchor):
    i=s.find(anchor)
    if i<0:return s
    a=s.rfind('<tr',0,i);b=s.index('</tr>',i)+5
    return s[:a]+s[b:]
REPS={
'/var/www/rushxo.co.uk':[
 ('16-seater for the whole party','9-seater for the whole party'),
 ('Virtuosa parties fill our 8- and 16-seaters weekly','Virtuosa parties fill our 9-seater weekly'),
 ('Saloon to 16-seater, at fixed fares.','Saloon to 9-seater, at fixed fares.'),
],
'/docker/lutontaxitransfers/html':[
 ('featuring nine and sixteen seater vehicles','featuring nine seater vehicles'),
 ('with nine and sixteen seaters and several cars','with nine seaters and several cars'),
 ('We run nine and sixteen seat minibuses alongside','We run nine seat minibuses alongside'),
],
'/docker/lutontaxi247/html':[
 ('A sixteen-seater takes twelve large cases. ',''),
 (' is \u00a3228 and a sixteen-seater \u00a3323 one way',' is \u00a3228 one way'),
 (' or a sixteen-seater minibus',' minibus'),
],
'/docker/getlondontransfer/html':[
 ('Book a 9-seater or 16-seater for bigger groups.','Book a 9-seater for bigger groups.'),
],
}
RXES={
'/var/www/rushxo.co.uk':[(re.compile(r'sixteen-seat minibuses, twenty-four-seat \w+(?: \w+)?'),'nine-seat minibuses')],
'/docker/getlondontransfer/html':[(re.compile(r'<li><strong>16-seater minibus[^<]*</strong>[^<]*</li>'),'')],
}
for root in set(list(REPS)+list(RXES))|{'/docker/heathrowlicensedtaxis/html'}:
    c=0
    for f in walk(root):
        s=W.get(f) or rd(f);o=s
        for a,b in REPS.get(root,[]):s=s.replace(a,b)
        for rx,b in RXES.get(root,[]):s=rx.sub(b,s)
        if '16-seater minibus, on request' in s:s=cutrow(s,'16-seater minibus, on request')
        if s!=o:W[f]=s;c+=1
    print(root.split('/')[-2],'changed',c)
print('total files',len(W))
if GO:
    with tarfile.open('/root/backups/b1229/fix22-%d.tgz'%time.time(),'w:gz') as z:
        for f in W:
            if os.path.exists(f):z.add(f)
    for f,h in W.items():open(f,'w',encoding='utf-8').write(h)
    print('BACKED UP AND WRITTEN',len(W))
