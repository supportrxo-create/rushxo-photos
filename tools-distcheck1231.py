import json, glob, re, math, html, sys
D = '/docker/getlondontransfer/html/'

def hv(a, b):
    R = 3958.8
    p1, p2 = math.radians(a['lat']), math.radians(b['lat'])
    dl = math.radians(b['lng'] - a['lng'])
    dp = p2 - p1
    return 2 * R * math.asin(math.sqrt(math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2))

seen = {}
for f in sorted(glob.glob('/root/px/intent123*.json')):
    try:
        d = json.load(open(f))
    except Exception as e:
        print('bad', f, e); continue
    for o in d:
        seen[o['slug']] = o

out = []
for s, o in seen.items():
    m = re.search(r'(\d+)(?: to (\d+))? miles', o['answer'])
    if not m:
        out.append([s, 'noans', 0, 0, []]); continue
    a = (int(m.group(1)) + int(m.group(2) or m.group(1))) / 2
    try:
        h = hv(o['from'], o['to'])
    except Exception:
        h = 0
    try:
        t = html.unescape(re.sub('<[^>]+>', ' ', open(D + s + '.html').read()))
    except Exception:
        out.append([s, 'nofile', a, h, []]); continue
    nums = sorted({int(x) for x in re.findall(r'(\d+)\s*(?:-|to)?\s*(?:\d+\s*)?miles?\b', t)})
    odd = [n for n in nums if n >= 3 and (n > a*1.45 + 2 or n < a/1.45 - 2)]
    r = a/h if h > 0.5 else 0
    flag = []
    if h > 0.5 and not (1.0 <= r <= 1.9):
        flag.append('ratio%.2f' % r)
    if odd:
        flag.append('other' + ','.join(map(str, odd[:6])))
    if flag:
        out.append([s, ' '.join(flag), a, round(h, 1), odd])

print('pages', len(seen), 'flagged', len(out))
json.dump(out, open('/root/px/distcheck.json', 'w'))
for x in out:
    print(x[0][:38], '|', x[1], '|', x[2], x[3])
