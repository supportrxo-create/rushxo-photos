"""Wave I: 4 budget-airline demographic pages + homepage block links on ltt/gat/ath/glt.
Dry run by default; --apply backs up then writes."""
import sys,os,tarfile,time
import run5,content18
run5.C=content18
run5.NEW={(s,p) for _,s,p,*_ in content18.PAGES}
HOME={
 'ltt':('/docker/lutontaxitransfers/html/index.html','<!--ltthome29-->',
        '/guides/early-wizz-easyjet-flights-luton/','Early Wizz and easyJet flights: the 4am pickup'),
 'gat':('/docker/gatwick-airporttaxis/site/index.html','<!--gathome29-->',
        '/blog/gatwick-budget-flights-taxi-or-train/','Taxi or train to Gatwick? An honest answer'),
 'ath':('/docker/airporttaxihire/site/index.html','<!--athhome29-->',
        '/guides/stansted-transfers-east-london-essex/','Stansted from east London and Essex'),
 'glt':('/docker/getlondontransfer/html/index.html','<!--glthome29-->',
        '/blog/budget-airline-london-airport-planner/','Budget airlines: which London airport?'),
}
def extras():
    out={};prob=0
    for k,(f,m,a,t) in HOME.items():
        s=open(f,encoding='utf-8').read()
        if m not in s:print('NO MARKER',k);prob+=1;continue
        j=s.index('</ul></section>',s.index(m))
        if 'href="%s"'%a not in s:
            out[f]=s[:j]+'<li><a href="%s">%s</a></li>'%(a,t)+s[j:]
    return out,prob
if __name__=='__main__':
    GO='--apply' in sys.argv
    run5.build()
    ex,prob=extras()
    prob+=run5.bad
    print('pages',len(run5.W),'extras',len(ex),'problems',prob)
    if GO and not prob:
        allf={**run5.W,**ex}
        with tarfile.open('/root/backups/b1229/wave-i-%d.tgz'%time.time(),'w:gz') as z:
            for f in allf:
                if os.path.exists(f):z.add(f)
        for f,h in allf.items():
            os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN',len(allf))
