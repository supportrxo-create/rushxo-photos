import re
f = '/docker/lutontaxi247/html/luton-airport-to-reading-taxi/index.html'
h = open(f, encoding='utf-8').read()
i = h.find('<main'); j = h.find('</main>')
b = h[i:j]
# print skeleton: tags with class/id, text trimmed
out = re.sub(r'>([^<]{40,})<', lambda m: '>' + m.group(1)[:30] + '…<', b)
out = re.sub(r'<(svg|script|style)\b.*?</\1>', '', out, flags=re.S)
out = re.sub(r'\s+', ' ', out)
open('/root/px/skel.txt', 'w').write(out)
print(len(out))
print(re.findall(r'<title>.*?</title>', h), re.findall(r'<script type="application/ld\+json">.{0,80}', h))
