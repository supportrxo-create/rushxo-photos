#!/usr/bin/env python3
# wfccanon1230: WFC sitewide canonical audit + fix (user: "lots of canonical in wfc")
# Rules: every page needs exactly one canonical on https://www.woodfordchauffeurcars.co.uk
#  - missing -> add self-canonical
#  - wrong host (http://, non-www, other domain) -> rewrite to www host, same path
#  - canonical target that does not exist on disk -> repoint to self
#  - multiple canonical tags -> keep the first, drop the rest
#  - cross-page canonicals to existing targets are intentional consolidations: left alone
import os, re, json, sys

APPLY = '--apply' in sys.argv
ROOT = '/var/www/woodfordchauffeurcars.co.uk'
HOST = 'https://www.woodfordchauffeurcars.co.uk'
CAN_RE = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]*>', re.I)
HREF_RE = re.compile(r'href=["\']([^"\']+)["\']', re.I)
LOG = open('/root/px/wfccanon1230.jsonl', 'a')

def self_url(rel):
    if rel.endswith('/index.html'):
        return HOST + '/' + rel[:-len('index.html')].lstrip('/') if rel != 'index.html' else HOST + '/'
    return HOST + '/' + rel

def target_exists(url):
    if not url.startswith(HOST):
        return False
    p = url[len(HOST):].split('?')[0].split('#')[0]
    if p in ('', '/'):
        return True
    fs = os.path.join(ROOT, p.lstrip('/'))
    if p.endswith('/'):
        return os.path.isfile(os.path.join(fs, 'index.html'))
    if os.path.isfile(fs):
        return True
    return os.path.isfile(os.path.join(fs, 'index.html'))

stats = {'ok': 0, 'missing': 0, 'badhost': 0, 'broken': 0, 'multi': 0, 'crossok': 0, 'nohead': 0}
samples = {k: [] for k in stats}
changed = 0

for dp, dn, fn in os.walk(ROOT):
    if 'booking-logs' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        path = os.path.join(dp, f)
        rel = os.path.relpath(path, ROOT)
        try:
            s = open(path, encoding='utf-8', errors='surrogateescape').read()
        except Exception:
            continue
        orig = s
        tags = CAN_RE.findall(s)
        my = self_url(rel)
        note = None
        if len(tags) > 1:
            stats['multi'] += 1
            if len(samples['multi']) < 8: samples['multi'].append(rel)
            first = True
            for t in tags:
                if first:
                    first = False
                    continue
                s = s.replace(t, '')
            tags = tags[:1]
            note = 'multi'
        if not tags:
            if '</head>' in s:
                s = s.replace('</head>', '<link rel="canonical" href="' + my + '">\n</head>', 1)
                stats['missing'] += 1
                if len(samples['missing']) < 8: samples['missing'].append(rel)
                note = (note or '') + '+missing'
            else:
                stats['nohead'] += 1
                if len(samples['nohead']) < 8: samples['nohead'].append(rel)
        else:
            tag = tags[0]
            m = HREF_RE.search(tag)
            href = m.group(1) if m else ''
            if href.startswith('//'):
                href = 'https:' + href
            fixed = None
            if not href:
                fixed = my
            elif not href.startswith(HOST):
                mm = re.match(r'https?://(www\.)?woodfordchauffeurcars\.co\.uk(/.*)?$', href)
                if mm:
                    fixed = HOST + (mm.group(2) or '/')
                    stats['badhost'] += 1
                    if len(samples['badhost']) < 8: samples['badhost'].append(rel + ' -> ' + href)
                elif href.startswith('/'):
                    fixed = HOST + href
                    stats['badhost'] += 1
                    if len(samples['badhost']) < 8: samples['badhost'].append(rel + ' -> ' + href)
                else:
                    fixed = my
                    stats['broken'] += 1
                    if len(samples['broken']) < 8: samples['broken'].append(rel + ' -> ' + href)
            if fixed is None and not target_exists(href):
                fixed = my
                stats['broken'] += 1
                if len(samples['broken']) < 8: samples['broken'].append(rel + ' -> ' + href)
            if fixed is None:
                if href.rstrip('/') == my.rstrip('/'):
                    stats['ok'] += 1
                else:
                    stats['crossok'] += 1
                    if len(samples['crossok']) < 12: samples['crossok'].append(rel + ' -> ' + href)
            else:
                newtag = '<link rel="canonical" href="' + fixed + '">'
                s = s.replace(tag, newtag, 1)
                note = (note or '') + '+fixed'
        if s != orig:
            changed += 1
            if APPLY:
                open(path, 'w', encoding='utf-8', errors='surrogateescape').write(s)
                LOG.write(json.dumps({'rel': rel, 'note': note}) + '\n')

print('ok(self):', stats['ok'])
print('intentional cross-page:', stats['crossok'])
for k in ('missing', 'badhost', 'broken', 'multi', 'nohead'):
    print(k + ':', stats[k], '|', '; '.join(samples[k][:6]))
print('crossok samples:', '; '.join(samples['crossok'][:10]))
print('files changed:', changed, 'MODE:', 'APPLIED' if APPLY else 'DRY-RUN')
