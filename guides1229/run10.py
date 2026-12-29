"""Woodford sitewide footer nav: one 'Service areas and transfers' block inserted
before the footer on every .html page. Byte-safe, marker-guarded, dry run by default."""
import os,sys,tarfile,time
ROOT='/var/www/woodfordchauffeurcars.co.uk/'
M=b'<!--wfnav29-->'
LINKS=[
 ('/kent-luxury-chauffeur-cruise-transfers/','Kent chauffeur transfers'),
 ('/essex-chauffeur-airport-cruise-transfers/','Essex chauffeur transfers'),
 ('/surrey-executive-chauffeur-transfers/','Surrey chauffeur transfers'),
 ('/hertfordshire-chauffeur-airport-transfers/','Hertfordshire chauffeur transfers'),
 ('/berkshire-bucks-chauffeur-transfers/','Berkshire and Bucks chauffeur transfers'),
 ('/east-anglia-to-heathrow-southampton-chauffeur/','East Anglia to Heathrow and Southampton'),
 ('/oxfordshire-cotswolds-to-heathrow-southampton-chauffeur/','Oxfordshire and Cotswolds transfers'),
 ('/dorset-hampshire-to-heathrow-gatwick-chauffeur/','Dorset and Hampshire to the airports'),
 ('/london-station-transfers-kings-cross-euston-to-southampton-heathrow/','London station transfers'),
 ('/uk-intercity-chauffeur-transfers-to-london-heathrow-southampton/','UK intercity chauffeur transfers'),
 ('/st-pancras-eurostar-chauffeur-transfers-london/','St Pancras Eurostar transfers'),
 ('/family-airport-transfers-child-seats.html','Family transfers with child seats'),
 ('/private-chauffeur-day-trips-from-london/','Private day trips from London'),
 ('/airport-parking-vs-chauffeur.html','Airport parking vs a chauffeur'),
]
BLOCK=(M.decode()+'<style>.wfnav29{max-width:1100px;margin:34px auto 14px;padding:0 20px;'
 'font-size:14px;line-height:1.5;text-align:left}.wfnav29 h2{font-size:16px;margin:0 0 10px}'
 '.wfnav29 ul{list-style:none;margin:0;padding:0;display:grid;'
 'grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:6px 18px}'
 '.wfnav29 a{color:inherit;text-decoration:underline}</style>'
 '<section class="wfnav29"><h2>Service areas and transfers</h2><ul>'
 +''.join('<li><a href="%s">%s</a></li>'%(a,t) for a,t in LINKS)
 +'</ul></section>').encode()

for a,_ in LINKS:
    r=ROOT+a.strip('/')
    assert os.path.isfile(r) or os.path.isfile(r+'/index.html'),('missing target',a)

files=[]
for dp,dn,fn in os.walk(ROOT):
    dn[:]=[d for d in dn if 'bak' not in d.lower()]
    for f in fn:
        if f.endswith('.html'):files.append(os.path.join(dp,f))
W={};done=0;nofoot=[]
for f in files:
    d=open(f,'rb').read()
    if M in d:done+=1;continue
    i=d.rfind(b'<footer')
    if i<0:nofoot.append(f);continue
    W[f]=d[:i]+BLOCK+d[i:]
print('html files',len(files),'| to change',len(W),'| already done',done,'| no footer',len(nofoot))
for f in nofoot[:6]:print('  no footer:',f[len(ROOT):])
for f in list(W)[:3]:print('  sample:',f[len(ROOT):])
if '--apply' in sys.argv:
    with tarfile.open('/root/backups/b1229/wfc-footer-%d.tgz'%time.time(),'w:gz') as z:
        for f in W:z.add(f)
    for f,d in W.items():open(f,'wb').write(d)
    print('BACKED UP AND WRITTEN',len(W))
