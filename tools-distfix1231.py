"""Fix route-distance statements on GLT pages that contradict the page's own
planner answer and the straight-line distance. Dry run unless --apply.
Only touches sentences that describe THIS route's distance."""
import json, glob, re, math, sys, os, shutil, html as H
APPLY = '--apply' in sys.argv
D = '/docker/getlondontransfer/html/'
BK = '/root/backups/distfix1231/'

def hv(a, b):
    R = 3958.8
    p1, p2 = math.radians(a['lat']), math.radians(b['lat'])
    dl = math.radians(b['lng'] - a['lng']); dp = p2 - p1
    return 2*R*math.asin(math.sqrt(math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2))

# per-slug overrides of the answer distance where the answer itself is wrong
OVR = {'tottenham-to-stansted-taxi': 30}

seen = {}
for f in sorted(glob.glob('/root/px/intent123*.json')):
    try:
        for o in json.load(open(f)): seen[o['slug']] = o
    except Exception: pass

ROUTE = r'(?:journey|trip|route|road distance|drive|run|transfer|distance|ride|it is|that is|is about|is around|is roughly|is approximately|approximately|roughly|about|around)'
tot = 0; pages = 0
for s, o in seen.items():
    m = re.search(r'(\d+)(?: to (\d+))? miles', o['answer'])
    if not m: continue
    lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
    try: h = hv(o['from'], o['to'])
    except Exception: continue
    if h < 6: continue
    fix_ans = OVR.get(s)
    if not fix_ans and hi < h: fix_ans = int(round(h*1.25))
    good_lo, good_hi = h*1.0, h*1.9
    p = D + s + '.html'
    if not os.path.exists(p): continue
    src = open(p).read(); new = src
    flab = o['from']['label'].split(',')[0].split(' (')[0]
    tlab = o['to']['label'].split(',')[0].split(' (')[0]
    names = [re.escape(x) for x in {flab, tlab, tlab.replace(' Airport', ''), flab.replace(' Airport', '')} if len(x) > 2]
    nm = '|'.join(names)
    target = fix_ans or (lo if lo == hi else None)
    tgt_txt = str(fix_ans) if fix_ans else (str(lo) if lo == hi else '%d to %d' % (lo, hi))
    changes = []
    def rep(mm):
        n = int(mm.group('n'))
        if n < 3: return mm.group(0)
        if good_lo <= n <= good_hi and not fix_ans: return mm.group(0)
        if fix_ans and n == fix_ans: return mm.group(0)
        ctx = mm.group('pre')
        if re.search(r'nearest|station|stop|walk', ctx, re.I): return mm.group(0)
        # must be about this route: mention an endpoint name or route wording right before
        both = all(re.search(x, ctx, re.I) for x in [re.escape(flab), re.escape(tlab.replace(' Airport',''))])
        strong = re.search(r'(road distance|journey of|trip of|route is|drive is|run of|over about|distance is)[^.]{0,25}$', ctx, re.I)
        faq = re.search(r'"text": "(About|Around|Roughly)\W*$', ctx)
        if not (both or strong or faq): return mm.group(0)
        if re.search(r'central London|London is|of London', ctx, re.I) and not re.search(r'London', flab + tlab): return mm.group(0)
        # skip "N miles north/south of ..." geography statements
        if re.match(r'\s*(?:north|south|east|west|from the|outside|of central)', mm.group('post'), re.I): return mm.group(0)
        changes.append((n, H.unescape(ctx[-50:])))
        pre = re.sub(r'\d+(?:\.\d)?\s*(?:to|-|\u2013)\s*$', '', mm.group('pre'))
        return pre + tgt_txt + mm.group('mid') + mm.group('post')
    pat = re.compile(r'(?P<pre>[^<>.]{0,80}?)\b(?P<n>\d{1,3})(?:\.\d)?(?P<mid>[ -](?:\d+ )?miles?|-mile)(?P<post>[^<>]{0,25})', re.I)
    new = pat.sub(rep, src)
    if fix_ans:
        # also fix the planner answer text
        for a0 in {'%d miles' % lo, '%d to %d miles' % (lo, hi)}:
            if a0 in new: new = new.replace(a0, '%d miles' % fix_ans); changes.append((lo, 'answer'))
    if changes and new != src:
        pages += 1; tot += len(changes)
        print('##', s, '| ans', lo, hi, '| crow %.1f' % h)
        for n, c in changes[:6]: print('   ', n, '->', tgt_txt, '|', c)
        if APPLY:
            os.makedirs(BK, exist_ok=True)
            if not os.path.exists(BK + s + '.html'): shutil.copy(p, BK + s + '.html')
            open(p, 'w').write(new)
print('pages', pages, 'changes', tot, 'applied' if APPLY else 'dry-run')
