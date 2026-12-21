#!/usr/bin/env python3
"""Polish UI of all hub pages: route links become gold pill chips with hover,
county/group headings get accents. Also report which hubs lack a photo."""
import glob, os, re

ROOT = '/var/www/rushxo.co.uk'
CSS = '''<style id="rx-polish">
.rl{columns:unset!important;-webkit-columns:unset!important}
.rl li{display:inline-block;background:rgba(255,255,255,.05);border:1px solid rgba(212,169,74,.28);
border-radius:999px;padding:.32rem .9rem;margin:.24rem;transition:all .15s ease}
.rl li:hover{background:rgba(212,169,74,.16);border-color:#d4a94a;transform:translateY(-2px);
box-shadow:0 4px 12px rgba(0,0,0,.25)}
.rl li a{text-decoration:none}
h3.grp{margin:1.6rem 0 .4rem;font-size:1.08rem;letter-spacing:.02em}
h3.grp a{color:#d4a94a!important;text-decoration:none}
h3.grp a:hover{text-decoration:underline}
h2.cty{letter-spacing:.03em}
.rx-trust span:hover{background:rgba(212,169,74,.3)}
</style>'''

targets = sorted(glob.glob(ROOT + '/*-transfers.html')) + [ROOT + '/city-to-city-transfers.html',
                                                           ROOT + '/train-station-transfers.html']
done = 0
for f in targets:
    if not os.path.isfile(f):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'rx-polish' in s or '</head>' not in s:
        continue
    s = s.replace('</head>', CSS + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(s)
    done += 1
print('polished:', done)

missing = []
for f in sorted(glob.glob(ROOT + '/*-transfers.html')):
    slug = os.path.basename(f).replace('-transfers.html', '')
    if not any(os.path.isfile(ROOT + f'/photos/{slug}{e}') for e in ('.jpg', '.jpeg', '.webp')):
        missing.append(slug)
print('hubs missing a photo (' + str(len(missing)) + '):')
print(' '.join(missing))
