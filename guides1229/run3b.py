"""Move four Get London Transfer improvements from retired (redirecting) pages to the live ones."""
import sys,os,re,tarfile,time,glob
import gen,run3
from run3 import rd,S,EX
R=S['glt']['root'];c=dict(S['glt'],w='100%')
body={f:b for k,f,a,su,b in run3.I if k=='glt'}
mpv=body['blog/gatwick-mpv-luggage-guide.html']
for a,z in [('|Six adults|Six large cases|8-seat minibus','|Six adults|Six large cases|8-seater, for more room'),
 ('|Eight adults|One large case each|Ask about two vehicles','|Eight adults|Eight large cases|8-seater, completely full'),
 ('The more seats you use, the less space is left for cases. Seven people and six large cases will not normally fit in one MPV.','The figures above are upper limits for standard cases. If you would fill every seat and every case space, choose the next size up or ask us first.'),
 ('''## Which Gatwick terminal?
Check whether you need North or South before you travel, and put it on your booking. If you go to the wrong one, a free shuttle train links them in about two minutes.
''','')]:
    assert a in mpv,a; mpv=mpv.replace(a,z)
T=[('cruise-transfer-southampton-guide.html','<h2>Booking</h2>',body['blog/cruise-transfer-southampton-guide.html']),
('business-travel-london-chauffeur.html','<h2>Booking</h2>',body['blog/business-travel-london-chauffeur.html']),
('gatwick-mpv-luggage-guide.html','<h2>Gatwick terminals</h2>',mpv),
('blog/heathrow-airport-pickup-meeting-points.html','<!-- contact-box:start -->',body['blog/heathrow-pickup-guide.html'])]
W={}
for f,an,b in T:
    s=rd(R+f)
    if 'nb29more' in s: print('already',f);continue
    assert s.count(an)==1,(f,s.count(an))
    i=s.index(an);W[R+f]=s[:i]+'<!--nb29more-->'+gen.css(c)+EX+'<div class="nb29 nb29i">'+gen.md(b)+'</div>'+s[i:];print('ok',f)
if '--apply' in sys.argv:
    with tarfile.open('/root/backups/b1229/batch3b-%d.tgz'%time.time(),'w:gz') as z:
        for p in W: z.add(p)
    for p,h in W.items(): open(p,'w',encoding='utf-8').write(h)
    old=sorted(glob.glob('/root/backups/b1229/batch3-*.tgz'))[0]
    with tarfile.open(old) as z:
        for f in ('cruise-transfer-southampton-guide','business-travel-london-chauffeur','gatwick-mpv-luggage-guide','heathrow-pickup-guide'):
            p=R+'blog/'+f+'.html';open(p,'wb').write(z.extractfile(p[1:]).read())
    print('WRITTEN, retired files restored')
