import re, sys
f = '/docker/lutontaxi247/html/luton-airport-to-reading-taxi/index.html'
h = open(f, encoding='utf-8').read()
i = h.find('<main'); j = h.find('</main>')
print('HEAD:', len(h[:i]), 'MAIN:', j - i, 'TAIL:', len(h) - j)
b = h[i:j]
for m in re.finditer(r'<(h[1-3]|section|div class="[^"]*")[^>]*>', b):
    pass
print(re.findall(r'<h[23][^>]*>(.*?)</h[23]>', b))
print([x for x in re.findall(r'<script type="application/ld\+json">(.{0,120})', h)])
print(re.findall(r'<title>.*?</title>|<meta name="description"[^>]*>|<link rel="canonical"[^>]*>', h))
print(re.findall(r'<section[^>]*>', b)[:20])
sents = re.findall(r'[^.>]*Reading[^.<]*', re.sub(r'<[^>]+>', ' ', b))
print(len(sents)); [print('-', s.strip()[:160]) for s in sents[:40]]
