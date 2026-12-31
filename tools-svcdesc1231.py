"""Make the Service schema description mileage/time match the page's planner answer.
Dry run unless --apply. Also unifies Brackley to 70 miles."""
import json, glob, re, os, shutil, sys
APPLY = '--apply' in sys.argv
D = '/docker/getlondontransfer/html/'; BK = '/root/backups/svcdesc1231/'
seen = {}
for f in sorted(glob.glob('/root/px/intent123*.json')):
    try:
        for o in json.load(open(f)): seen[o['slug']] = o
    except Exception: pass
n = 0
for s, o in seen.items():
    p = D + s + '.html'
    if not os.path.exists(p): continue
    src = open(p).read()
    m = re.search(r'(\d+)(?: to (\d+))? miles', o['answer'])
    if not m: continue
    lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
    if s == 'london-to-brackley-taxi':
        lo = hi = 70
    dist = '%d miles' % lo if lo == hi else '%d to %d miles' % (lo, hi)
    def rep(mm):
        k = int(mm.group(1))
        if lo * 0.85 <= k <= hi * 1.15: return mm.group(0)
        return 'fixed at booking. About ' + dist + '. '
    new = re.sub(r'fixed at booking\. (\d+) miles, about \d+ min(?:utes)? door to door\. ', rep, src)
    if s == 'london-to-brackley-taxi':
        new = re.sub(r'\b(?:56|66|76) miles', '70 miles', new)
    if new != src:
        n += 1; print('fix', s)
        if APPLY:
            os.makedirs(BK, exist_ok=True)
            if not os.path.exists(BK + s + '.html'): shutil.copy(p, BK + s + '.html')
            open(p, 'w').write(new)
print('pages', n, 'applied' if APPLY else 'dry-run')
