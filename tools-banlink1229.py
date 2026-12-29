#!/usr/bin/env python3
"""Banbury: link the new reverse pages in, and add them to the sitemap.

A new page with no inbound link is an orphan, so each forward twin gains a link
to its reverse, and /routes/ gains the full set.
"""
import os, re, sys, json, html as H, datetime

ROOT = '/docker/banburytaxis/site'
SITE = 'https://banburytaxis.com'
LOG = '/root/px/banlink1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

if UNDO:
    n = 0
    if os.path.exists(LOG):
        for line in open(LOG, encoding='utf-8'):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if os.path.exists(r['p']):
                open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

revs = sorted(d for d in os.listdir(ROOT)
              if d.endswith('-to-banbury-taxi') and os.path.isdir(os.path.join(ROOT, d)))
print('reverse pages on disk: %d' % len(revs))

def title_of(slug):
    f = os.path.join(ROOT, slug, 'index.html')
    m = re.search(r'<title>([^<|]*)', open(f, encoding='utf-8', errors='replace').read())
    return m.group(1).strip() if m else slug.replace('-', ' ').title()

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
linked = 0

# 1. each forward twin links to its reverse
for rev in revs:
    base = rev[:-len('-to-banbury-taxi')]
    fwd = os.path.join(ROOT, 'banbury-to-%s-taxi' % base)
    f = os.path.join(fwd, 'index.html')
    if not os.path.exists(f):
        continue
    h = open(f, encoding='utf-8', errors='replace').read()
    href = '/%s/' % rev
    if 'href="%s"' % href in h:
        continue
    t = title_of(rev)
    li = '<li><a href="%s">%s</a></li>' % (href, H.escape(t))
    # drop it into the existing Related pages list
    m = re.search(r'(<h2[^>]*>\s*Related pages\s*</h2>\s*<ul[^>]*>)', h, re.I)
    if m:
        out = h[:m.end()] + li + h[m.end():]
    else:
        i = h.find('</main>')
        if i < 0:
            continue
        out = h[:i] + '<section class="wrap"><h2>Coming the other way</h2><ul>%s</ul></section>' % li + h[i:]
    if out != h:
        linked += 1
        if APPLY:
            logfh.write(json.dumps({'p': f, 'o': h}) + '\n'); logfh.flush()
            open(f, 'w', encoding='utf-8').write(out)

print('forward twins given a reverse link: %d' % linked)

# 2. /routes/ lists them all
rf = os.path.join(ROOT, 'routes', 'index.html')
if os.path.exists(rf):
    h = open(rf, encoding='utf-8', errors='replace').read()
    missing = [r for r in revs if 'href="/%s/"' % r not in h]
    if missing:
        items = ''.join('<li><a href="/%s/">%s</a></li>' % (r, H.escape(title_of(r))) for r in missing)
        block = ('<section class="wrap"><h2>Into Banbury</h2>'
                 '<p>Coming the other way: a pre-booked car from these places into Banbury, '
                 'at a fixed fare agreed when you book.</p><ul class="cols">%s</ul></section>' % items)
        i = h.find('</main>')
        if i > 0:
            out = h[:i] + block + h[i:]
            if APPLY:
                logfh.write(json.dumps({'p': rf, 'o': h}) + '\n'); logfh.flush()
                open(rf, 'w', encoding='utf-8').write(out)
            print('/routes/ gains %d links' % len(missing))
    else:
        print('/routes/ already lists them')
else:
    print('/routes/ not found')

# 3. sitemap
sm = os.path.join(ROOT, 'sitemap.xml')
if os.path.exists(sm):
    h = open(sm, encoding='utf-8', errors='replace').read()
    today = datetime.date.today().isoformat()
    add = [r for r in revs if '%s/%s/' % (SITE, r) not in h]
    if add:
        entries = ''.join('<url><loc>%s/%s/</loc><lastmod>%s</lastmod>'
                          '<changefreq>monthly</changefreq><priority>0.7</priority></url>\n'
                          % (SITE, r, today) for r in add)
        out = h.replace('</urlset>', entries + '</urlset>', 1)
        if APPLY:
            logfh.write(json.dumps({'p': sm, 'o': h}) + '\n'); logfh.flush()
            open(sm, 'w', encoding='utf-8').write(out)
        print('sitemap gains %d urls' % len(add))
    else:
        print('sitemap already current')
else:
    print('sitemap.xml not found')

if logfh:
    logfh.close()
print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
