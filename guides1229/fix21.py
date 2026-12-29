"""Final fleet-purge pass: booking-form JS, calculators and last prose stragglers.
Dry run by default; --apply backs up then writes."""
import sys,os,re,tarfile,time
GO='--apply' in sys.argv
W={}
def rd(f):return open(f,encoding='utf-8').read()
def walk(root):
    for dp,_,fs in os.walk(root):
        if 'getlondontransfer-booking' in dp or 'taxionthego-booking' in dp:continue
        for fn in fs:
            if fn.endswith('.html'):yield os.path.join(dp,fn)

REPS={
'/docker/getlondontransfer/html':[
 (''',\n{n:"16 Seater",sub:"Ford Transit 16-seat minibus",pax:16,bags:16,rate:4.83,min:61.75,img:"/images/9-seater.jpg?v=4"}\n];''','\n];'),
 (''',\n{k:"minibus16",n:"16-seat Minibus",m:"Mercedes Sprinter 16-seat",s:16,c:16,note:"Big groups - or ask us to split you across two cars."}];''','];'),
 ('Our 9-seater and 16-seater options are ideal','Our 9-seater option is ideal'),
],
'/var/www/woodfordchauffeurcars.co.uk':[
 ('Our Mercedes-Benz Sprinter minibus carries up to 16 passengers with luggage.','Our Mercedes-Benz 9-seater minibus carries up to 8 passengers with luggage.'),
 ('a group of 7 to 16 passengers to Heathrow?','a group of 7 or 8 passengers to Heathrow?'),
],
'/docker/heathrowlicensedtaxis/html':[
 ('we can send a 16-seater or several cars together','we can send several cars together'),
],
'/var/www/rushxo.co.uk':[
 ('and 8&ndash;16 seaters on request','and 9-seaters on request'),
 ('8-seater and 16-seater minibuses to any UK airport','9-seater minibuses to any UK airport'),
 ('8 to 16 seats, driver included','9 seats, driver included'),
 ('16-seat minibus, 24-seat midi coach','9-seat minibus'),
 ('1 to 49. Saloon','1 to 8. Saloon'),
],
}
RXES={
'/docker/getlondontransfer/html':[(re.compile(r'<li>16-seater to Stansted:[^<]*</li>'),'')],
'/docker/heathrowlicensedtaxis/html':[(re.compile(r'<li><strong>16-seater minibus</strong>.*?</li>',re.S),'')],
}
for root in list(REPS)+[r for r in RXES if r not in REPS]:
    c=0
    for f in walk(root):
        s=W.get(f) or rd(f);o=s
        for a,b in REPS.get(root,[]):s=s.replace(a,b)
        for rx,b in RXES.get(root,[]):s=rx.sub(b,s)
        if s!=o:W[f]=s;c+=1
    print(root.split('/')[-2],'changed',c)
print('total files',len(W))
if GO:
    with tarfile.open('/root/backups/b1229/fix21-%d.tgz'%time.time(),'w:gz') as z:
        for f in W:
            if os.path.exists(f):z.add(f)
    for f,h in W.items():open(f,'w',encoding='utf-8').write(h)
    print('BACKED UP AND WRITTEN',len(W))
