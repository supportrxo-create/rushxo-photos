import re, glob, os
R = '/docker/heathrowlicensedtaxis/html'
rows = []
for d in glob.glob(R + '/heathrow-to-*/index.html'):
    h = open(d, encoding='utf-8').read()
    m = re.search(r'about (\d+) miles', h); f = re.findall(r'<td class="r">from &pound;(\d+)</td>', h)
    if m and len(f) >= 5: rows.append((int(m.group(1)), [int(x) for x in f[:5]], d.split('/')[-2][11:]))
rows.sort()
for r in rows[::max(1, len(rows) // 40)]: print(r)
import statistics
xs = [r[0] for r in rows]; ys = [r[1][0] for r in rows]
n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs); a = my - b * mx
print('N', n, 'saloon = %.1f + %.3f*mi' % (a, b))
for k, nm in enumerate(['exec', 'mpv', 'vclass', 'mini']):
    rs = [r[1][k + 1] / r[1][0] for r in rows]; print(nm, round(statistics.median(rs), 3))
