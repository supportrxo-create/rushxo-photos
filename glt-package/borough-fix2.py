#!/usr/bin/env python3
import re, glob
ROOT = '/var/www/rushxo.co.uk'

# 1) remove the stray '</body></html' + broken label fragment wherever it occurs
BROKEN = re.compile(r'</body>\s*</html(?!>)(?:</div>|<div>|<i>\d+</i>[A-Za-z ]+|</section>)*', re.S)
fixed = []
for f in glob.glob(ROOT + '/**/*.html', recursive=True):
    s = open(f, encoding='utf-8', errors='ignore').read()
    if '</html<' not in s:
        continue
    t = BROKEN.sub('', s)
    if t != s:
        open(f, 'w', encoding='utf-8').write(t)
        fixed.append(f.split('/')[-1])
print('broken fragments removed on', len(fixed), 'pages:', ' '.join(fixed[:8]))

# 2) move the booking block to just under the banner on the borough page
F = ROOT + '/london-borough-transfers.html'
s = open(F, encoding='utf-8', errors='ignore').read()
m = re.search(r'<section class="rx-top">.*?</section>', s, re.S)
if m and 'rx-top-moved' not in s:
    blk = m.group(0)
    s = s[:m.start()] + s[m.end():]
    # drop the now-empty "03 Routes" label left in front of where it was
    first = s.find('<section class="s">')
    s = (s[:first] + '<section class="s" id="rx-top-moved"><div class="wrap">' + blk + '</div></section>' + s[first:])
    open(F, 'w', encoding='utf-8').write(s)
    print('booking block moved under the banner')
