"""Fleet truth purge, all remaining sites: no 16-seater (and no 12-seat claims);
the large vehicle is one 9-seater carrying 8 passengers.
Dry run by default; --apply backs up then writes. Reports leftovers."""
import sys,os,re,tarfile,time
GO='--apply' in sys.argv
W={}
def rd(f):return open(f,encoding='utf-8').read()
def walk(root):
    for dp,_,fs in os.walk(root):
        if 'getlondontransfer-booking' in dp or 'taxionthego-booking' in dp:continue
        for fn in fs:
            if fn.endswith('.html'):yield os.path.join(dp,fn)

COMMON=[('For larger parties we offer twelve and sixteen-seat options','For larger parties we offer a nine-seat option'),
        ('<h2>Minibuses (8 to 16 seats)</h2>','<h2>Minibuses (up to 9 seats)</h2>'),
        ('MPV and minibus options for 8-16 passengers','MPV and minibus options for up to 8 passengers')]
PERROOT={
'/docker/heathrowlicensedtaxis/html':[
 ('saloon, executive, MPV, V-Class, 9-seater and 16-seater minibuses','saloon, executive, MPV, V-Class and 9-seater minibuses'),
 ('an MPV, a Mercedes V-Class or a 9- or 16-seat minibus','an MPV, a Mercedes V-Class or a 9-seat minibus'),
 ('an MPV, a V-Class or a 9- or 16-seat minibus','an MPV, a V-Class or a 9-seat minibus'),
],
'/var/www/woodfordchauffeurcars.co.uk':[
 ('Saloon, executive, V-Class and up to 16-seat minibuses from one operator','Saloon, executive, V-Class and 9-seat minibuses from one operator'),
 ('Can you carry a group of 7 to 16 passengers to Gatwick?','Can you carry a group of 7 or 8 passengers to Gatwick?'),
],
'/var/www/rushxo.co.uk':[
 ('Cars to 16-seaters','Cars to 9-seaters'),
 ('Celebration groups to 16</div><div class="amt">16-seater','Celebration groups to 8</div><div class="amt">9-seater'),
 ('An MPV, 8-, 9- or 16-seater keeps','An MPV or 9-seater keeps'),
 ("that's exactly what the 16-seater exists for","that's exactly what the 9-seater exists for"),
 ('our 8- and 16-seaters swallow a long-voyage haul','our 9-seater swallows a long-voyage haul'),
 ('Bigger parties take the 16-seater.','Bigger parties take the 9-seater.'),
 ('16-seater-minibus-luton.html','airport-transfers.html'),
 ('16-seater-minibus-heathrow.html','airport-transfers.html'),
],
'/docker/getlondontransfer/html':[
 ('up to 9 and 16-seat vehicles','9-seat vehicles'),
 ('9 and 16-seat vehicles','9-seat vehicles'),
 ('V-Class and MPVs, up to 9 and 16-seat','V-Class, MPVs and 9-seat'),
],
}
HLTRX=re.compile(r'A 16-seater minibus is available for larger groups \(from &pound;[^)]{0,40}\)\.?')
ROOTS=['/docker/getlondontransfer/html','/var/www/woodfordchauffeurcars.co.uk',
 '/docker/heathrowlicensedtaxis/html','/docker/gatwick-airporttaxis/site',
 '/docker/airporttaxihire/site','/var/www/rushxo.co.uk',
 '/docker/banburytaxis/site','/docker/taxionthego/html']
for root in ROOTS:
    reps=COMMON+PERROOT.get(root,[])
    c=0
    for f in walk(root):
        s=W.get(f) or rd(f);o=s
        for a,b in reps:s=s.replace(a,b)
        if root=='/docker/heathrowlicensedtaxis/html':
            s=HLTRX.sub('A 9-seater minibus is available for larger groups.',s)
        if s!=o:W[f]=s;c+=1
    print(root.split('/')[-2],'changed',c)
# RX 16-seater page -> soft redirect
RXP='/var/www/rushxo.co.uk/16-seater-minibus-luton.html'
if os.path.exists(RXP):
    W[RXP]=('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Minibus Transfers</title>'
        '<link rel="canonical" href="https://rushxo.co.uk/airport-transfers.html"><meta name="robots" content="noindex">'
        '<meta http-equiv="refresh" content="0;url=/airport-transfers.html"></head>'
        '<body><p>Our minibus is a 9-seater. <a href="/airport-transfers.html">See airport transfers</a>.</p></body></html>')
    print('redirect',RXP)
sm='/var/www/rushxo.co.uk/sitemap.xml'
if os.path.exists(sm):
    s=W.get(sm) or rd(sm)
    s2=re.sub(r'<url><loc>https://rushxo\.co\.uk/16-seater-minibus-luton\.html</loc>.*?</url>\n?','',s,flags=re.S)
    if s2!=s:W[sm]=s2;print('sitemap drop rx 16-seater')
print('total files',len(W))
RXSCAN=re.compile(r'[^\n]{0,60}(?:16[- ]seat|12[- ]seat|twelve[- ]seat|sixteen[- ]seat|16 passengers|16 people)[a-z]*[^\n]{0,40}')
for root in ROOTS:
    n=0;shown=set()
    for f in walk(root):
        s=W.get(f) or rd(f)
        for m in RXSCAN.finditer(s):
            n+=1;k=m.group(0)[-70:]
            if k not in shown and len(shown)<6:
                shown.add(k);print('LEFT',root.split('/')[-2],f.split('/')[-1],'|',m.group(0)[-120:])
    print('LEFTOVER',root.split('/')[-2],n)
if GO:
    with tarfile.open('/root/backups/b1229/fix20-%d.tgz'%time.time(),'w:gz') as z:
        for f in W:
            if os.path.exists(f):z.add(f)
    for f,h in W.items():open(f,'w',encoding='utf-8').write(h)
    print('BACKED UP AND WRITTEN',len(W))
