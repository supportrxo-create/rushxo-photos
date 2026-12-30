#!/usr/bin/env python3
# tplfix1230: template fixes found in visual QA sweep 2026-12-30
# 1) GLT + WFC std-header: shrink breakpoint 1250px -> 1460px (header overflowed /
#    "Book now" wrapped in the 1250-1450px window)
# 2) GAT: .full uses calc(50% - 50vw) margins -> 8px sidescroll (scrollbar width);
#    inject html{overflow-x:clip}
import os, sys

APPLY = '--apply' in sys.argv

JOBS = [
    ('/docker/getlondontransfer/html', '@media(max-width:1250px){#glt-std', '@media(max-width:1460px){#glt-std'),
    ('/var/www/woodfordchauffeurcars.co.uk', '@media(max-width:1250px){#wcc-std', '@media(max-width:1460px){#wcc-std'),
]
GAT_ROOT = '/docker/gatwick-airporttaxis/site'
GAT_NEEDLE = 'margin-left:calc(50% - 50vw)'
GAT_MARK = 'gatfx1230'
GAT_INJ = '<style id="gatfx1230">html{overflow-x:clip}</style></head>'

def walk(root):
    for dp, dn, fn in os.walk(root):
        if 'booking-logs' in dp:
            continue
        for f in fn:
            if f.endswith('.html'):
                yield os.path.join(dp, f)

tot = {}
for root, old, new in JOBS:
    n = 0
    for p in walk(root):
        try:
            s = open(p, encoding='utf-8', errors='surrogateescape').read()
        except Exception:
            continue
        if old in s:
            if APPLY:
                open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s.replace(old, new))
            n += 1
    tot[root] = n
    print(root, 'breakpoint-fixed:', n, flush=True)

n = skip = 0
for p in walk(GAT_ROOT):
    try:
        s = open(p, encoding='utf-8', errors='surrogateescape').read()
    except Exception:
        continue
    if GAT_NEEDLE not in s or GAT_MARK in s:
        continue
    if '</head>' not in s:
        skip += 1
        continue
    if APPLY:
        open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s.replace('</head>', GAT_INJ, 1))
    n += 1
print(GAT_ROOT, 'overflow-clip injected:', n, 'skipped-no-head:', skip, flush=True)
print('MODE:', 'APPLIED' if APPLY else 'DRY-RUN', flush=True)
