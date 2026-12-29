#!/usr/bin/env python3
"""Differentiate the shared rx1226 USP chip row across GAT, LT247 and LTT.

The three sites share one reskin1225 template: identical chip markup, identical
dashed-pill styling, identical wording on ~11,800 pages. Task #9: same approved
claims, but each site gets its own phrasing, order, shape and hover behaviour.
The site's existing accent colour is read from its own stylesheet and reused,
so nothing clashes. Claims are the ones already published on these pages
(fixed fare, meet and greet, flight & ship tracking, 60-minute free airport
wait) -- reworded, never extended.
"""
import os, re, sys, json

SITES = {
    'gat': ('/docker/gatwick-airporttaxis/site', [
        'Price fixed when you book',
        'Driver meets you in arrivals',
        'We track flights &amp; ships',
        'Free 60-minute airport wait',
    ], ('{background:#16233a;border:1px solid %(ac)s;border-radius:10px;'
        'padding:.34rem .8rem;font-size:.82rem;color:#ead9ae;'
        'transition:transform .15s ease,background .15s ease}'
        '.rx1226 .chips span:hover{transform:translateY(-2px);background:#1b2c49}')),
    'lt247': ('/docker/lutontaxi247/html', [
        'No surge &mdash; fare agreed up front',
        '60 minutes&rsquo; airport waiting included',
        'Flight &amp; ship tracking as standard',
        'Name-board meet &amp; greet',
    ], ('{background:#0f1a2c;border:0;border-left:3px solid %(ac)s;'
        'border-radius:4px;padding:.34rem .8rem;font-size:.82rem;color:#ead9ae;'
        'transition:transform .15s ease,border-left-width .15s ease}'
        '.rx1226 .chips span:hover{transform:translateX(3px);border-left-width:6px}')),
    'ltt': ('/docker/lutontaxitransfers/html', [
        'Fare locked at booking',
        'Meet &amp; greet with name board',
        'Live flight &amp; ship tracking',
        'An hour of airport waiting free',
    ], ('{background:transparent;border:0;border-bottom:2px solid %(ac)s;'
        'border-radius:0;padding:.3rem .45rem;font-size:.84rem;color:#ead9ae;'
        'transition:color .15s ease,border-color .15s ease}'
        '.rx1226 .chips span:hover{color:#fff}')),
}
SKIP = {'booking-logs', 'node_modules', '.git'}
key = sys.argv[1]
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
root, chips, css = SITES[key]
LOG = '/root/px/usp1229-%s.jsonl' % key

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

RULE = re.compile(r'\.rx1226 \.chips span\{[^}]*\}')
CHIPROW = re.compile(r'(<(?:div|p|ul)[^>]*class="chips"[^>]*>)[\s\S]*?(</(?:div|p|ul)>)')
ACCENT = re.compile(r'\.chips span\{[^}]*?(#[0-9a-fA-F]{3,6})')

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
done = skipped = 0
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='replace').read()
        if 'rx1226' not in h:
            continue
        am = ACCENT.search(h)
        ac = am.group(1) if am else '#4da6ff'
        out, n1 = RULE.subn('.rx1226 .chips span' + (css % {'ac': ac}), h, count=1)
        new_row = '\\1' + ''.join('<span>%s</span>' % c for c in chips) + '\\2'
        out, n2 = CHIPROW.subn(new_row, out, count=1)
        if n1 and n2:
            done += 1
            if APPLY:
                logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
                open(p, 'w', encoding='utf-8').write(out)
        else:
            skipped += 1

print('%s %s: %d pages restyled, %d had rx1226 but no matching rule/row'
      % (key, 'APPLIED' if APPLY else 'DRY RUN', done, skipped))
if logfh:
    logfh.close()
    print('undo log: %s' % LOG)
