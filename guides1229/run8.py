"""Wave C: 4 Woodford hub pages, reusing run5's machinery. Dry run; --apply writes."""
import sys,os,tarfile,time
import run5,content8
run5.C=content8
run5.NEW={(s,p) for _,s,p,*_ in content8.PAGES}
if __name__=='__main__':
    GO='--apply' in sys.argv
    run5.build()
    print('files',len(run5.W),'problems',run5.bad)
    if GO and not run5.bad:
        with tarfile.open('/root/backups/b1229/wave-d-%d.tgz'%time.time(),'w:gz') as z:
            for f in run5.W:
                if os.path.exists(f):z.add(f)
        for f,h in run5.W.items():
            os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN')
