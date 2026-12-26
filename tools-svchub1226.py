#!/usr/bin/env python3
# svchub1226: style the "Book by service" nav as tappable tiles (grid on desktop, 2 columns on phone).
import os, re, sys, tarfile
R = '/docker/getlondontransfer/html'; APPLY = '--apply' in sys.argv
CSS = ('<style id="svc1226">'
       '.svc-hub ul{columns:auto!important;list-style:none;padding:0;margin:12px 0 0;display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px;line-height:1.3!important}'
       '.svc-hub li{margin:0}'
       '.svc-hub li a{display:flex;align-items:center;justify-content:space-between;min-height:48px;padding:12px 14px;border:1px solid rgba(127,127,127,.35);'
       'border-radius:10px;background:rgba(127,127,127,.08);text-decoration:none;font-weight:600;color:inherit;transition:background .15s,border-color .15s}'
       '.svc-hub li a:after{content:"\\2192";opacity:.6;margin-left:8px}'
       '.svc-hub li a:hover,.svc-hub li a:focus{background:rgba(127,127,127,.18);border-color:rgba(127,127,127,.6)}'
       '@media(max-width:600px){.svc-hub ul{grid-template-columns:1fr 1fr;gap:8px}.svc-hub li a{font-size:.92rem;padding:10px 12px}}'
       '</style>')
ch = []
for dp, dn, fn in os.walk(R):
    dn[:] = [d for d in dn if not d.startswith(('.', 'assets', 'img', 'images', 'css', 'js'))]
    for f in fn:
        if not f.endswith('.html') or '.bak' in f: continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='ignore').read()
        if 'svc-hub' not in h or 'svc1226' in h: continue
        h2 = re.sub(r'(<nav\b[^>]*class="svc-hub")', lambda m: CSS + m.group(1), h, 1)
        if h2 == h: h2 = re.sub(r'(<nav\b[^>]*aria-label="Book by service")', lambda m: CSS + m.group(1), h, 1)
        if h2 != h: ch.append((p, h2))
print('pages', len(ch))
if APPLY:
    with tarfile.open('/root/px/svchub1226.tgz', 'w:gz') as t:
        for p, _ in ch: t.add(p)
    for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
    print('APPLIED')
