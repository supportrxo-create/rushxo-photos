import re, sys, collections
p = sys.argv[1]
h = open(p, encoding='utf-8').read()
body = re.sub(r'<(script|style)\b.*?</\1>', '', h, flags=re.S)
print('TITLE', re.findall(r'<title>(.*?)</title>', h))
print('H1', re.findall(r'<h1[^>]*>(.*?)</h1>', body, re.S))
hs = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<h[23][^>]*>(.*?)</h[23]>', body, re.S)]
print('HEADINGS', len(hs)); print(' | '.join(hs))
print('DUP HEADINGS', [k for k, v in collections.Counter(hs).items() if v > 1])
# empty headings: heading directly followed by another heading or closing section
print('EMPTY', re.findall(r'<h[23][^>]*>([^<]{0,60})</h[23]>\s*(?:</section>|</div>\s*</section>|<h[23])', body))
t = re.sub(r'<[^>]+>', ' ', body); t = re.sub(r'\s+', ' ', t)
for m in re.finditer(r'.{0,60}(?:&pound;|£)\s?\d+.{0,40}', t): print('PRICE:', m.group(0))
print('COPYRIGHT', len(re.findall(r'©|&copy;', h)), 'LEGAL', len(re.findall(r'[Ll]icen[cs]ed', t)))
ps = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S)]
print('DUP PARAS', [(x[:70], n) for x, n in collections.Counter(ps).items() if n > 1 and len(x) > 30])
print('MARKERS', re.findall(r'<!--[a-z0-9_]+-->', h))
