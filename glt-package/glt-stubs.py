#!/usr/bin/env python3
"""Wrap bare GLT stub route pages in the standard site template (header, menu, footer)."""
import re, glob, os, shutil
D = '/docker/getlondontransfer/html'
donor = open(D + '/euston-to-gatwick-taxi.html', encoding='utf-8', errors='ignore').read()
mo = re.search(r'<main[^>]*>', donor); mc = donor.rfind('</main>')
if not mo or mc < 0:
    raise SystemExit('donor has no <main>')
PRE, POST = donor[:mo.end()], donor[mc:]
n = 0
for f in glob.glob(D + '/*-to-*-taxi.html'):
    if os.path.getsize(f) >= 8192: continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if '<footer' in s or '<main' in s: continue
    head = s[:s.find('</head>')]
    body = s[s.find('<body>') + 6: s.rfind('</body>')]
    title = re.search(r'<title>.*?</title>', head, re.S)
    desc = re.search(r'<meta name="?description"? content="[^"]*">', head)
    canon = re.search(r'<link rel="?canonical"? href="?([^">\s]+)"?>', head)
    p = PRE
    if title: p = re.sub(r'<title>.*?</title>', title.group(0), p, count=1, flags=re.S)
    if desc:  p = re.sub(r'<meta name="description" content="[^"]*">', desc.group(0).replace('name=description', 'name="description"'), p, count=1)
    if canon: p = re.sub(r'(<link rel="canonical" href=")[^"]*(")', rf'\g<1>{canon.group(1)}\g<2>', p, count=1)
    p = re.sub(r'<script type="application/ld\+json">.*?</script>', '', p, flags=re.S)  # donor's route schema
    shutil.copy(f, '/root/xlink-backup/glt-stub-' + os.path.basename(f))
    open(f, 'w', encoding='utf-8').write(p + '<div class="container" style="max-width:1100px;margin:0 auto;padding:20px">'
                                          + body + '</div>' + POST)
    n += 1
print('stub pages wrapped in the site template:', n)
