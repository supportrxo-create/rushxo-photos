#!/usr/bin/env python3
"""Link each newly built TOTG reverse page from its forward twin.

Route twins have no tgbox block, so this inserts a small cross-link box just
before </main> (or <footer> when main is unclosed). Idempotent via the
totgrevlink marker. Undo log included.
"""
import os, re, sys, json

ROOT = '/var/www/taxionthego.co.uk/routes'
CREATED = '/root/px/totgrev1229-created.txt'
LOG = '/root/px/totgrevlink1229.jsonl'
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

new_slugs = [os.path.basename(l.strip().rstrip('/')) for l in open(CREATED, encoding='utf-8') if l.strip()]
logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
linked = skipped = 0
for rev in new_slugs:
    m = re.match(r'(.+)-to-(.+)$', rev)
    if not m:
        skipped += 1; continue
    fwd = m.group(2) + '-to-' + m.group(1)
    tp = os.path.join(ROOT, fwd, 'index.html')
    if not os.path.isfile(tp):
        skipped += 1; continue
    th = open(tp, encoding='utf-8', errors='replace').read()
    if 'totgrevlink' in th or ('/routes/%s/' % rev) in th:
        skipped += 1; continue
    # display names from the new page's h1
    np = os.path.join(ROOT, rev, 'index.html')
    nh = open(np, encoding='utf-8', errors='replace').read()
    hm = re.search(r'<h1[^>]*>([^<]+?) to ([^<]+?) Taxi', nh)
    if not hm:
        skipped += 1; continue
    B, A = hm.group(1).strip(), hm.group(2).strip()
    box = ('<div class="tgbox totgrevlink"><p>Coming back the other way? '
           '<a href="/routes/%s/">%s to %s taxi &mdash; the reverse route</a></p></div>'
           % (rev, B, A))
    if '</main>' in th:
        out = th.replace('</main>', box + '</main>', 1)
    elif '<footer' in th:
        out = th.replace('<footer', box + '<footer', 1)
    else:
        skipped += 1; continue
    linked += 1
    if APPLY:
        logfh.write(json.dumps({'p': tp, 'o': th}) + '\n'); logfh.flush()
        open(tp, 'w', encoding='utf-8').write(out)

print('%s: %d twins linked, %d skipped' % ('APPLIED' if APPLY else 'DRY RUN', linked, skipped))
if logfh:
    logfh.close()
