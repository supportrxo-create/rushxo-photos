"""Woodford: make the homepage the strongest page for Heathrow/Gatwick/London <->
Southampton. Three layers: (1) homepage section with both-direction phrases,
(2) sitewide footer anchors to the homepage, (3) core route pages link up.
Dry run by default; --apply backs up then writes."""
import sys,os,re,glob,tarfile,time
ROOT='/var/www/woodfordchauffeurcars.co.uk/'
rd=lambda f:open(f,'rb').read()

def exists(p):
    r=ROOT+p.strip('/')
    return os.path.isfile(r) or os.path.isfile(r+'/index.html')

# reverse generic pages, if the site has them
rev={}
for k,pats in {'heathrow':['southampton-to-heathrow*','southampton-cruise-terminal-to-heathrow*'],
               'gatwick':['southampton-to-gatwick*','southampton-cruise-terminal-to-gatwick*'],
               'london':['southampton-to-london*','southampton-cruise-terminal-to-london*']}.items():
    hits=[]
    for p in pats: hits+= [h for h in glob.glob(ROOT+p) if 'celebrity' not in h and 'p-and-o' not in h and 'royal' not in h and 'msc' not in h and 'cunard' not in h and 'princess' not in h]
    rev[k]=hits[0][len(ROOT):] if hits else None
print('reverse pages:',rev)
def a(href,txt): return '<a href="/%s">%s</a>'%(href.lstrip('/'),txt)
revtxt={}
for k,lab in (('heathrow','Southampton to Heathrow'),('gatwick','Southampton to Gatwick'),('london','Southampton to London')):
    revtxt[k]=a(rev[k],lab) if rev[k] else '<strong>%s</strong>'%lab

HOME_BLOCK=('<!--core29--><style>.cr29{max-width:1100px;margin:28px auto 8px;padding:14px 20px 4px;'
 'font-size:15px;line-height:1.65;text-align:left;border-top:3px solid #d4a259}'
 '.cr29 h2{font-size:17px;margin:0 0 8px}.cr29 a{color:inherit;text-decoration:underline}</style>'
 '<section class="cr29"><h2>Southampton cruise runs, in both directions</h2>'
 '<p>The heart of our work is the airport-to-port corridor: '
 +a('heathrow-to-southampton-cruise-terminal.html','Heathrow to Southampton')+' for fly-cruisers, '
 +a('gatwick-to-southampton-cruise-terminal.html','Gatwick to Southampton')+' for South Terminal arrivals, and '
 +a('london-to-southampton-cruise-terminal.html','London to Southampton')+' from any hotel or station. '
 'Every run works in reverse at the same fixed fare: '+revtxt['heathrow']+' timed to your flight after disembarkation, '
 +revtxt['gatwick']+' for the journey home, and '+revtxt['london']+' when the cruise ends with a London stay. '
 'One car, the cases handled at both ends, and the driver watching the ship or the flight, not the clock.</p></section>')

OLDLI=b'<ul><li><a href="/chauffeur-service-areas/">All service areas and transfers</a></li>'
NEWLI=(b'<ul><li><a href="/">Heathrow to Southampton cruise transfers</a></li>'
       b'<li><a href="/">Gatwick and London to Southampton transfers</a></li>'
       b'<li><a href="/chauffeur-service-areas/">All service areas and transfers</a></li>')

UP=('<!--up29--><style>.up29{max-width:900px;margin:18px auto;padding:12px 16px;border-left:4px solid #d4a259;'
 'font-size:15px;line-height:1.6;text-align:left}.up29 a{color:inherit;text-decoration:underline}</style>'
 '<div class="up29">Part of our main corridor: <a href="/">Southampton cruise transfers from London, Heathrow and Gatwick</a>'
 ' — fares, the five terminals, and how boarding day actually runs.</div>')
UPPAGES=['heathrow-to-southampton-cruise-terminal.html','gatwick-to-southampton-cruise-terminal.html',
 'london-to-southampton-cruise-terminal.html']+[v for v in rev.values() if v]

if __name__=='__main__':
    GO='--apply' in sys.argv;W={};bad=0
    for p in ['heathrow-to-southampton-cruise-terminal.html','gatwick-to-southampton-cruise-terminal.html','london-to-southampton-cruise-terminal.html']:
        if not exists(p):print('MISSING',p);bad+=1
    # 1. homepage block
    s=open(ROOT+'index.html',encoding='utf-8',errors='surrogateescape').read()
    if '<!--core29-->' not in s:
        i=s.rfind('<footer')
        W[ROOT+'index.html']=(s[:i]+HOME_BLOCK+s[i:]).encode('utf-8','surrogateescape')
        print('homepage block ready')
    # 2. footer anchors sitewide
    n=0
    for dp,dn,fn in os.walk(ROOT):
        dn[:]=[d for d in dn if 'bak' not in d.lower()]
        for f in fn:
            if not f.endswith('.html'):continue
            p=os.path.join(dp,f);d=W.get(p) or rd(p)
            if OLDLI in d and b'Heathrow to Southampton cruise transfers</a></li>' not in d:
                W[p]=d.replace(OLDLI,NEWLI,1);n+=1
    print('footer anchors on',n,'pages')
    # 3. route pages link up
    for p in UPPAGES:
        f=ROOT+p
        if not os.path.isfile(f):continue
        d=(W.get(f) or rd(f)).decode('utf-8','surrogateescape')
        if '<!--up29-->' in d:continue
        m=re.search(r'</h1>',d)
        if not m:print('NO H1',p);continue
        j=d.find('<h2',m.end())
        j=j if j>0 else d.rfind('<footer')
        W[f]=(d[:j]+UP+d[j:]).encode('utf-8','surrogateescape')
        print('link-up added:',p)
    print('files',len(W),'problems',bad)
    if GO and not bad:
        with tarfile.open('/root/backups/b1229/core29-%d.tgz'%time.time(),'w:gz') as z:
            for f in W:z.add(f)
        for f,d in W.items():open(f,'wb').write(d)
        print('BACKED UP AND WRITTEN')
