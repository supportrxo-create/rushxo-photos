#!/usr/bin/env python3
# tplclean1226 (DeepSeek review, zero-risk items):
#  1) delete empty <section> blocks (no visible text, no img/iframe/form/table/svg/picture/video)
#  2) delete the short "Contact us" box that only links to /all-routes.html when a "Contact us 24/7" box follows it
#  3) delete empty <div class="wrap"></div>
import os, re, sys, tarfile
R = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/docker/getlondontransfer/html'
APPLY = '--apply' in sys.argv
SEC = re.compile(r'<section\b[^>]*>(?:(?!<section\b|</section>).)*?</section>', re.S | re.I)
KEEP = re.compile(r'<(img|iframe|form|table|svg|picture|video|input|button|canvas|object|embed)\b', re.I)
def empty(block):
    if KEEP.search(block): return False
    t = re.sub(r'<!--.*?-->', '', block, flags=re.S)
    t = re.sub(r'<(script|style)\b.*?</\1>', 'X', t, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'&nbsp;|&#160;', ' ', t)
    return t.strip() == ''
SHORT = re.compile(r'<section class="contact-box"[^>]*>\s*(?:<div[^>]*>\s*)?<p[^>]*>\s*<a href="/all-routes\.html"[^>]*>[^<]*</a>\s*</p>\s*(?:</div>\s*)?</section>\s*(?=<section class="contact-box")', re.S)
WRAP = re.compile(r'<div class="wrap">\s*</div>')
st = {'sec': 0, 'cb': 0, 'wrap': 0}; ch = []
for dp, dn, fn in os.walk(R):
    dn[:] = [d for d in dn if not d.startswith('.')]
    for f in fn:
        if not f.endswith('.html') or '.bak' in f: continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='ignore').read(); h0 = h
        def rs(m):
            if empty(m.group(0)): st['sec'] += 1; return ''
            return m.group(0)
        h = SEC.sub(rs, h)
        h, n = SHORT.subn('', h); st['cb'] += n
        h, n = WRAP.subn('', h); st['wrap'] += n
        if h != h0: ch.append((p, h))
print(st, 'files', len(ch))
if APPLY:
    with tarfile.open('/root/px/tplclean1226-%s.tgz' % os.path.basename(R.rstrip('/')), 'w:gz') as t:
        for p, _ in ch: t.add(p)
    for p, h in ch: open(p, 'w', encoding='utf-8').write(h)
    print('APPLIED')
