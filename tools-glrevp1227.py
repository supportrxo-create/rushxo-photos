#!/usr/bin/env python3
# glrevp1227: paragraph-level fix for held reverse pages.
#   dump  <page>            -> numbered text of text elements in <main> before the "About <place>"/"Other ... pickups" part
#   apply <page> <fix.json> -> replace inner text of those numbered elements ({"12": "new text", ...}); "" deletes element
import re, sys, json, html
mode, page = sys.argv[1], sys.argv[2]
h = open(page, encoding='utf-8').read()
ms = h.find('<main'); stop = len(h)
for pat in (r'<h2[^>]*>\s*Other [^<]*pickups', r'<h2[^>]*>\s*About ', r'<h2[^>]*>\s*More routes'):
    m = re.compile(pat).search(h, ms)
    if m: stop = min(stop, m.start())
EL = re.compile(r'<(p|li|h1|h2|h3|summary|td)\b([^>]*)>(.*?)</\1>', re.S)
items = []
for m in EL.finditer(h, ms, stop):
    inner = m.group(3)
    if re.search(r'<(p|li|table|ul|ol|div|section)\b', inner): continue
    txt = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', inner))).strip()
    if len(txt) < 3: continue
    items.append((m.start(), m.end(), m.group(1), m.group(2), txt))
# also accordion answers inside <details> after summary
if mode == 'dump':
    for i, it in enumerate(items): print('%d\t%s\t%s' % (i, it[2], it[4]))
else:
    fx = json.load(open(sys.argv[3], encoding='utf-8'))
    out = h
    for i in sorted((int(k) for k in fx), reverse=True):
        s, e, tag, attrs, _ = items[i]; new = fx[str(i)]
        if new == '__DELDETAILS__':
            ds = out.rfind('<details', 0, s); de = out.find('</details>', e)
            if ds != -1 and de != -1: out = out[:ds] + out[de+10:]
            continue
        rep = '' if new == '' else '<%s%s>%s</%s>' % (tag, attrs, html.escape(new, quote=False), tag)
        out = out[:s] + rep + out[e:]
    open(page, 'w', encoding='utf-8').write(out); print('applied', len(fx))
