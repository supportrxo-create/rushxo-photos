#!/usr/bin/env python3
import glob, re, os, shutil
D = '/docker/getlondontransfer/html'
n = 0
for f in glob.glob(D + '/*-to-london-city-airport-taxi.html'):
    s = open(f, encoding='utf-8', errors='ignore').read()
    if '<h1' in s:
        continue
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    title = (t.group(1).split('|')[0].strip() if t else os.path.basename(f)[:-5].replace('-', ' ').title())
    m = re.search(r'<nav class="breadcrumb">.*?</(?:nav|p)>', s, re.S)
    if not m:
        print('no main/nav in', os.path.basename(f)); continue
    shutil.copy(f, '/root/xlink-backup/glt-h1-' + os.path.basename(f))
    s = s[:m.end()] + f'<h1 style="margin:12px 0 8px;line-height:1.2">{title} &mdash; Fixed Fare</h1>' + s[m.end():]
    open(f, 'w', encoding='utf-8').write(s)
    n += 1
print('h1 added to', n, 'pages')
