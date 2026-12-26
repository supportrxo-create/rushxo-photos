#!/usr/bin/env python3
# mcta1226: sticky phone call bar on GLT pages that lack one (phone only); repair existing bar whose "Book Now" is plain text.
import os, sys, tarfile
R = '/docker/getlondontransfer/html'; APPLY = '--apply' in sys.argv
TEL = 'tel:+442088889988'
BAR = ('<style id="mcta1226">.mcta1226{display:none}@media(max-width:760px){.mcta1226{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:95;gap:8px;'
       'padding:10px 12px;background:#0A101E;border-top:1px solid rgba(255,255,255,.12);box-shadow:0 -8px 24px rgba(0,0,0,.45)}'
       '.mcta1226 a{flex:1;display:flex;align-items:center;justify-content:center;min-height:46px;border-radius:10px;font-weight:700;text-decoration:none;font-size:.95rem}'
       '.mcta1226 .c{background:#f5b942;color:#0A101E}.mcta1226 .b{border:1px solid rgba(255,255,255,.35);color:#fff}body{padding-bottom:72px}}</style>'
       '<div class="mcta1226" role="region" aria-label="Quick booking"><a class="c" href="' + TEL + '">&#128222; Call 020 8888 9988</a>'
       '<a class="b" href="/booking.html">Book online &rarr;</a></div>')
OLD = '<div class="mob-cta">Book Now &rarr;<a'
NEW = '<div class="mob-cta"><a class="btn" href="' + TEL + '">&#128222; Call</a><a'
add = fix = 0; ch = []
for dp, dn, fn in os.walk(R):
    dn[:] = [d for d in dn if not d.startswith('.')]
    for f in fn:
        if not f.endswith('.html') or '.bak' in f: continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='ignore').read()
        h2 = h
        if OLD in h2: h2 = h2.replace(OLD, NEW); fix += 1
        if 'mob-cta' not in h2 and 'mcta1226' not in h2 and 'svc-hub' in h2:
            i = h2.rfind('</body>')
            if i > 0: h2 = h2[:i] + BAR + h2[i:]; add += 1
        if h2 != h: ch.append((p, h2))
print('bar added', add, 'existing bar repaired', fix, 'files', len(ch))
if APPLY:
    with tarfile.open('/root/px/mcta1226.tgz', 'w:gz') as t:
        for p, _ in ch: t.add(p)
    for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
    print('APPLIED')
