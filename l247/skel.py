import re, sys, os
p = sys.argv[1]
if os.path.isdir(p): p = os.path.join(p, 'index.html')
h = open(p, encoding='utf-8').read()
i = h.find('<main'); j = h.find('</main>')
print('FILE', p, len(h), 'main', i, j)
print(re.findall(r'<title>.*?</title>', h))
print([x[:70] for x in re.findall(r'<script type="application/ld\+json">(.{0,70})', h)])
b = h[i:j] if i >= 0 else h
out = re.sub(r'>([^<]{50,})<', lambda m: '>' + m.group(1)[:40] + '…<', b)
out = re.sub(r'<(svg|script|style)\b.*?</\1>', '', out, flags=re.S)
out = re.sub(r'\s+', ' ', out)
print(out[:int(sys.argv[2]) if len(sys.argv) > 2 else 3000])
t = re.sub(r'<[^>]+>', ' ', h)
print('PRICES', re.findall(r'£\s?\d+', t)[:20])
print('MARKERS', re.findall(r'<!--[a-z0-9_]+-->', h))
