"""Wave H: 2 release-calendar pages + ATH homepage block link + WFC hub link.
Dry run by default; --apply backs up then writes."""
import sys,os,tarfile,time,html
import run5,content17
e=html.escape
run5.C=content17
run5.NEW={(s,p) for _,s,p,*_ in content17.PAGES}
HUB='/var/www/woodfordchauffeurcars.co.uk/chauffeur-service-areas/index.html'
def extras():
    out={};prob=0
    # WFC hub: Planning guides section
    s=open(HUB,encoding='utf-8').read()
    m='<h2>Planning guides</h2>'
    if m not in s:print('NO HUB SECTION');prob+=1
    else:
        j=s.index('</ul>',s.index(m))
        a='/blog/when-cruise-lines-release-new-itineraries/'
        if 'href="%s"'%a not in s:
            out[HUB]=s[:j]+'<li><a href="%s">When cruise lines release new itineraries</a></li>'%a+s[j:]
    # ATH homepage discovery block
    f='/docker/airporttaxihire/site/index.html'
    s=open(f,encoding='utf-8').read()
    m='<!--athhome29-->'
    if m not in s:print('NO ATH MARKER');prob+=1
    else:
        j=s.index('</ul></section>',s.index(m))
        a='/guides/when-airlines-release-flights/'
        if 'href="%s"'%a not in s:
            out[f]=s[:j]+'<li><a href="%s">When airlines release flights</a></li>'%a+s[j:]
    return out,prob
if __name__=='__main__':
    GO='--apply' in sys.argv
    run5.build()
    ex,prob=extras()
    prob+=run5.bad
    print('pages',len(run5.W),'extras',len(ex),'problems',prob)
    if GO and not prob:
        allf={**run5.W,**ex}
        with tarfile.open('/root/backups/b1229/wave-h-%d.tgz'%time.time(),'w:gz') as z:
            for f in allf:
                if os.path.exists(f):z.add(f)
        for f,h in allf.items():
            os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN',len(allf))
