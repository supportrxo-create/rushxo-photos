#!/usr/bin/env python3
"""Remove the photo we injected (class rx-photo) wherever the page already shows its own
content photo close by (within ~2500 chars after it, or anywhere before the first <h2>)."""
import glob, re, sys

ROOT = '/var/www/rushxo.co.uk'
FIX = '--fix' in sys.argv
OURS = re.compile(r'<img class="rx-photo"[^>]*>')
def content_img(tag):
    return 'rx-photo' not in tag and not re.search(r'logo|icon|\.svg|c\.gif|width="1"|badge|trustpilot', tag, re.I)

found = fixed = 0
ex = []
for f in glob.glob(ROOT + '/**/*.html', recursive=True):
    s = open(f, encoding='utf-8', errors='ignore').read()
    m = OURS.search(s)
    if not m:
        continue
    after = s[m.end(): m.end() + 2500]
    h2 = s.find('<h2', m.end())
    window = s[m.end(): h2 if 0 < h2 < m.end() + 6000 else m.end() + 2500]
    near = [t for t in re.findall(r'<img\b[^>]*>', after + window) if content_img(t)]
    if not near:
        continue
    found += 1
    if len(ex) < 5:
        ex.append(f.replace(ROOT, ''))
    if FIX:
        s = s[:m.start()] + s[m.end():]
        open(f, 'w', encoding='utf-8').write(s)
        fixed += 1
print('pages where our photo doubles up with the page photo:', found, '| fixed:', fixed)
print('examples:', ' '.join(ex))
