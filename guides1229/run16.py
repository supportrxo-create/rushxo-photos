"""Wave G: 2 Woodford pages + links into the Planning guides section of the
service-areas hub. Dry run by default; --apply backs up then writes."""
import sys,os,tarfile,time,html
import run5,content16
e=html.escape
run5.C=content16
run5.NEW={(s,p) for _,s,p,*_ in content16.PAGES}
HUB='/var/www/woodfordchauffeurcars.co.uk/chauffeur-service-areas/index.html'
ADD=[('/blog/london-day-trips-under-three-hours/','Day trips under three hours from London'),
     ('/travel-agents-cruise-transfer-partner/','For travel agents and cruise planners')]
def hub():
    s=open(HUB,encoding='utf-8').read()
    m='<h2>Planning guides</h2>'
    if m not in s:print('NO SECTION');return {},1
    j=s.index('</ul>',s.index(m))
    add=''.join('<li><a href="%s">%s</a></li>'%(a,e(t)) for a,t in ADD if 'href="%s"'%a not in s)
    if not add:return {},0
    return {HUB:s[:j]+add+s[j:]},0
if __name__=='__main__':
    GO='--apply' in sys.argv
    run5.build()
    hw,prob=hub()
    prob+=run5.bad
    print('pages',len(run5.W),'hub',len(hw),'problems',prob)
    if GO and not prob:
        allf={**run5.W,**hw}
        with tarfile.open('/root/backups/b1229/wave-g-%d.tgz'%time.time(),'w:gz') as z:
            for f in allf:
                if os.path.exists(f):z.add(f)
        for f,h in allf.items():
            os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN',len(allf))
