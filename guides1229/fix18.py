"""Fix pass: HLT empty mailto -> info@; remove invented 16-seater from both Luton
sites (fleet is one 9-seater, 8 passengers); LT247 visible address; Woodford
official-domain notice. Dry run by default; --apply backs up then writes.
Prints leftover 16-seat contexts for a second pass."""
import sys,os,re,tarfile,time
GO='--apply' in sys.argv
W={}
def rd(f):return open(f,encoding='utf-8').read()
def walk(root):
    for dp,_,fs in os.walk(root):
        for fn in fs:
            if fn.endswith('.html'):yield os.path.join(dp,fn)

# 1) HLT mailto
HLT='/docker/heathrowlicensedtaxis/html'
n=0
for f in walk(HLT):
    s=W.get(f) or rd(f)
    if 'href="mailto:"' in s:
        W[f]=s.replace('href="mailto:"','href="mailto:info@heathrowlicensedtaxis.co.uk"');n+=1
print('hlt mailto files',n)

# 2) 16-seater removal
REP={
'/docker/lutontaxitransfers/html':[
 ('Seven vehicle sizes, from a saloon to a 16-seater','Six vehicle sizes, from a saloon to a 9-seater'),
 ('<strong>Teams and parties of up to 16:</strong> 16-seater, so groups travel together','<strong>Teams and parties of up to 8:</strong> 9-seater, so groups travel together'),
 ('MPV, nine-seater and 16-seat minibus so everyone and every bag fits','MPV and a nine-seater so everyone and every bag fits'),
 ('Mercedes V-Class and 9 or 16 seater','Mercedes V-Class and 9 seater'),
 ('with 9 and 16 seater','with 9 seater'),
 ('<a href="/fleet/16-seater/">16-Seater<small>Large parties</small></a>',''),
],
'/docker/lutontaxi247/html':[
 ('and our 16-seater takes 16 passengers and 12 cases','and our 9-seater takes 8 passengers and their luggage'),
],
}
ROWRX=[re.compile(r'<tr><td>16[- ]seater</td>.*?</tr>',re.S),
       re.compile(r'<tr><td>16 people</td>.*?</tr>',re.S)]
for root,reps in REP.items():
    c=0
    for f in walk(root):
        s=W.get(f) or rd(f);o=s
        for a,b in reps:s=s.replace(a,b)
        for rx in ROWRX:s=rx.sub('',s)
        if s!=o:W[f]=s;c+=1
    print(root.split('/')[-2],'changed',c)

# 3) soft-redirect the 16-seater fleet pages
RED=[('/docker/lutontaxitransfers/html/fleet/16-seater/index.html','https://lutontaxitransfers.co.uk','/fleet/9-seater/'),
     ('/docker/lutontaxi247/html/vehicles/minibus/index.html','https://lutontaxi247.com','/vehicles/9-seater/')]
for f,base,tgt in RED:
    if os.path.exists(f):
        W[f]=('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>9-Seater Minibus</title>'
              '<link rel="canonical" href="%s%s"><meta name="robots" content="noindex">'
              '<meta http-equiv="refresh" content="0;url=%s"></head>'
              '<body><p>Our minibus is a 9-seater. <a href="%s">See the 9-seater minibus</a>.</p></body></html>')%(base,tgt,tgt,tgt)
        print('redirect',f,'->',tgt)
    else:print('NO PAGE',f)
# drop from sitemaps
for sm,loc in [('/docker/lutontaxitransfers/html/sitemap.xml','https://lutontaxitransfers.co.uk/fleet/16-seater/'),
               ('/docker/lutontaxi247/html/sitemap.xml','https://lutontaxi247.com/vehicles/minibus/')]:
    if os.path.exists(sm):
        s=W.get(sm) or rd(sm)
        s2=re.sub(r'<url><loc>'+re.escape(loc)+r'</loc>.*?</url>\n?','',s,flags=re.S)
        if s2!=s:W[sm]=s2;print('sitemap drop',loc)

# 4) LT247 address
ADDR='Luton Taxi 247, 134 Percival Way, Luton, Bedfordshire, LU2 9NU, United Kingdom.'
for f in ['/docker/lutontaxi247/html/index.html','/docker/lutontaxi247/html/contact/index.html','/docker/lutontaxi247/html/contact.html']:
    if not os.path.exists(f):continue
    s=W.get(f) or rd(f)
    if 'Percival Way' in s:continue
    m='&copy; 2026 Luton Taxi 247' if '&copy; 2026 Luton Taxi 247' in s else ('© 2026 Luton Taxi 247' if '© 2026 Luton Taxi 247' in s else None)
    if m:W[f]=s.replace(m,ADDR+' '+m,1);print('address',f)
    else:print('NO COPYRIGHT MARK',f)

# 5) Woodford official-domain notice
WF='/var/www/woodfordchauffeurcars.co.uk/index.html'
s=W.get(WF) or rd(WF)
if 'of29' not in s:
    note=('<p class="of29" style="max-width:1100px;margin:16px auto;padding:0 20px;font-size:14px">'
          'Woodford Chauffeur Cars has one official website, www.woodfordchauffeurcars.co.uk, and one phone number, 020 3667 8510. '
          'Please check the spelling of the web address: similarly named copycat domains are not us.</p>')
    i=s.rfind('<footer')
    if i>0:W[WF]=s[:i]+note+s[i:];print('woodford notice ok')
    else:print('NO FOOTER WF')

print('total files',len(W))
# leftovers
for root in REP:
    left=[]
    for f in walk(root):
        s=W.get(f) or rd(f)
        for m in re.finditer(r'.{60}16[- ]seat(?:er)?.{0,40}',s):
            left.append((f.replace(root,''),m.group(0)[-120:]))
    print('LEFTOVER',root.split('/')[-2],len(left))
    seen=set()
    for f,t in left:
        k=t[-80:]
        if k in seen:continue
        seen.add(k);print(' ',f,'|',t.replace('\n',' ')[:150])

if GO:
    with tarfile.open('/root/backups/b1229/fix18-%d.tgz'%time.time(),'w:gz') as z:
        for f in W:
            if os.path.exists(f):z.add(f)
    for f,h in W.items():open(f,'w',encoding='utf-8').write(h)
    print('BACKED UP AND WRITTEN',len(W))
