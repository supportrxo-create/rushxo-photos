#!/usr/bin/env python3
"""WFC: render each route page's OWN FAQPage schema as visible FAQ blocks.

1,361 of 1,589 route pages carry FAQPage JSON-LD (5-8 route-specific Q&As,
fares included) but show none of it to visitors. Schema marking up content a
page does not display is a Google spam-policy risk, and the visible FAQ is the
defining feature of the Southampton cruise template these pages are meant to
match. Nothing is invented: the questions and answers are taken verbatim from
each page's own schema.
"""
import os, re, sys, json, html as H

ROOT = '/var/www/woodfordchauffeurcars.co.uk'
LOG = '/root/px/wfcfaq1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

if UNDO:
    n = 0
    for line in open(LOG, encoding='utf-8'):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if os.path.exists(r['p']):
            open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

def clean(s):
    s = re.sub(r'<[^>]+>', ' ', s or '')
    return re.sub(r'\s+', ' ', H.unescape(s)).strip()

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
done = skipped = 0
for f in sorted(os.listdir(ROOT)):
    if not f.endswith('.html') or '-to-' not in f:
        continue
    p = os.path.join(ROOT, f)
    h = open(p, encoding='utf-8', errors='replace').read()
    if 'noindex' in h.lower() or h.count('<details') or 'wfc-faq-vis' in h:
        continue
    qa = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try:
            d = json.loads(m.group(1))
        except Exception:
            continue
        for it in (d if isinstance(d, list) else [d]):
            if isinstance(it, dict) and it.get('@type') == 'FAQPage':
                for q in it.get('mainEntity', []):
                    qt = clean(q.get('name'))
                    at = clean((q.get('acceptedAnswer') or {}).get('text'))
                    if qt and at:
                        qa.append((qt, at))
    if not qa:
        skipped += 1
        continue
    i = h.find('<footer')
    if i < 0:
        skipped += 1
        continue
    blocks = ''.join(
        '<details><summary>%s</summary><p>%s</p></details>'
        % (H.escape(q), H.escape(a)) for q, a in qa[:10])
    sec = ('<section class="wrap wfc-faq-vis"><h2>Questions about this journey</h2>'
           '%s</section>\n' % blocks)
    out = h[:i] + sec + h[i:]
    done += 1
    if APPLY:
        logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
        open(p, 'w', encoding='utf-8').write(out)

print('%s: %d pages gained a visible FAQ, %d skipped (no schema Q&A or no footer)'
      % ('APPLIED' if APPLY else 'DRY RUN', done, skipped))
if logfh:
    logfh.close()
    print('undo log: %s' % LOG)
