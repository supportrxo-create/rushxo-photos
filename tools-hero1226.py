#!/usr/bin/env python3
# hero1226: (1) style hero chips + buttons and collapse the empty right column of .rxh;
# (2) fix breadcrumb/link labels "Taxis from X" that point to a taxis-from-<other place> page (label taken from target <title>).
import os, re, sys, tarfile
R = '/docker/getlondontransfer/html'; APPLY = '--apply' in sys.argv
CSS = ('<style id="hero1226">'
       '.rxh:has(>.rxh-r:empty){display:block!important}.rxh-r:empty{display:none!important}'
       '.rxh .chips{margin:14px 0 4px}.rxh .chip{display:inline-flex;align-items:center;padding:6px 12px;border:1px solid rgba(255,255,255,.18);'
       'border-radius:999px;background:rgba(255,255,255,.06);font-size:.9rem;font-weight:600;line-height:1.2}'
       '.rxh .cta{margin-top:14px}.rxh .cta .btn{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:12px 20px;'
       'border-radius:10px;font-weight:700;text-decoration:none;line-height:1.2}'
       '.rxh .cta .btn.primary{background:#f5b942;color:#0A101E;border:1px solid #f5b942}'
       '.rxh .cta .btn.ghost{background:transparent;color:#fff;border:1px solid rgba(255,255,255,.35)}'
       '.rxh .cta .btn:hover,.rxh .cta .btn:focus{filter:brightness(1.08)}'
       '@media(max-width:600px){.rxh .cta{display:grid!important;grid-template-columns:1fr 1fr}.rxh .cta .btn.primary{grid-column:1/-1}.rxh .cta .btn{width:100%;padding:12px 10px;font-size:.95rem}}'
       '</style>')
titles = {}
def place(slug):
    if slug not in titles:
        t = ''
        try:
            h = open(os.path.join(R, 'taxis-from-%s.html' % slug), encoding='utf-8', errors='ignore').read(60000)
            m = re.search(r'<title>\s*Taxis from ([^|<]+?)\s*[|<]', h)
            t = m.group(1).strip() if m else ''
        except OSError: pass
        titles[slug] = t
    return titles[slug]
def slugify(s): return re.sub(r'[^a-z0-9]+', '-', s.lower().replace('&amp;', 'and')).strip('-')
LINK = re.compile(r'(<a href="/taxis-from-([a-z0-9-]+)\.html"[^>]*>)Taxis from ([^<]+)</a>')
JL = re.compile(r'"name": "Taxis from ([^"]+)", "item": "https://getlondontransfer\\.co\\.uk/taxis-from-([a-z0-9-]+)\\.html"')
st = {'css': 0, 'label': 0}; ch = []
for dp, dn, fn in os.walk(R):
    dn[:] = [d for d in dn if not d.startswith('.')]
    for f in fn:
        if not f.endswith('.html') or '.bak' in f: continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='ignore').read(); h0 = h
        if 'class="rxh' in h and 'hero1226' not in h and '</head>' in h:
            h = h.replace('</head>', CSS + '</head>', 1); st['css'] += 1
        def fx(m):
            slug, lab = m.group(2), m.group(3)
            if slugify(lab) == slug: return m.group(0)
            pl = place(slug)
            if not pl or slugify(pl) != slug and slugify(pl).replace('-', '') != slug.replace('-', ''): return m.group(0)
            st['label'] += 1; return m.group(1) + 'Taxis from ' + pl + '</a>'
        h = LINK.sub(fx, h)
        def fj(m):
            lab, slug = m.group(1), m.group(2)
            if slugify(lab) == slug: return m.group(0)
            pl = place(slug)
            if not pl or slugify(pl) != slug: return m.group(0)
            st['label'] += 1; return m.group(0).replace('"Taxis from ' + lab + '"', '"Taxis from ' + pl + '"')
        h = JL.sub(fj, h)
        if h != h0: ch.append((p, h))
print(st, 'files', len(ch))
if APPLY:
    with tarfile.open('/root/px/hero1226.tgz', 'w:gz') as t:
        for p, _ in ch: t.add(p)
    for p, h in ch: open(p, 'w', encoding='utf-8').write(h)
    print('APPLIED')
