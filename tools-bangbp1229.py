#!/usr/bin/env python3
"""Banbury: tie the site's schema to the verified Google Business Profile.

Source: the owner's Google listing (kgmid /g/11_241zz46), which shows the
business as "Banbury Taxis", taxi service, phone 01865 954060 (identical to the
site, left untouched), no street address -- a service-area profile.

Per the owner: area only. So every LocalBusiness/TaxiService block gains
  address  : locality Banbury, region Oxfordshire, country GB (no street,
             no postcode), only where no address exists yet
  sameAs   : the Google entity link (kgmid), added to any existing sameAs
Done by JSON parse and re-serialise, never regex, and each block must still
parse afterwards or the file is left alone.
"""
import os, re, sys, json

ROOT = '/docker/banburytaxis/site'
LOG = '/root/px/bangbp1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
GBP = 'https://www.google.com/search?kgmid=/g/11_241zz46'
ADDR = {"@type": "PostalAddress", "addressLocality": "Banbury",
        "addressRegion": "Oxfordshire", "addressCountry": "GB"}
SKIPD = {'booking-logs', 'node_modules', '.git', 'backups-seo-20261202', 'old-root-files'}
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)

if UNDO:
    n = 0
    if os.path.exists(LOG):
        for line in open(LOG, encoding='utf-8'):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if os.path.exists(r['p']):
                open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

def is_biz(it):
    t = it.get('@type', '')
    ts = t if isinstance(t, list) else [t]
    return any(x in ('LocalBusiness', 'TaxiService') for x in ts)

def _try(s):
    try:
        json.loads(s); return True
    except Exception:
        return False

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
touched = addr_n = same_n = 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIPD]
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='replace').read()
        if 'LocalBusiness' not in h and 'TaxiService' not in h:
            continue
        changed = False

        def fix(m):
            global changed, addr_n, same_n
            try:
                d = json.loads(m.group(2))
            except Exception:
                return m.group(0)
            items = d if isinstance(d, list) else [d]
            hit = False
            for it in items:
                if not isinstance(it, dict):
                    continue
                targets = [it] if is_biz(it) else []
                prov = it.get('provider')
                if isinstance(prov, dict) and is_biz(prov):
                    targets.append(prov)
                for t in targets:
                    if 'address' not in t:
                        t['address'] = dict(ADDR); addr_n += 1; hit = True
                    sa = t.get('sameAs')
                    if sa is None:
                        t['sameAs'] = [GBP]; same_n += 1; hit = True
                    elif isinstance(sa, list) and GBP not in sa:
                        sa.append(GBP); same_n += 1; hit = True
                    elif isinstance(sa, str) and sa != GBP:
                        t['sameAs'] = [sa, GBP]; same_n += 1; hit = True
            if not hit:
                return m.group(0)
            changed = True
            return m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(3)

        out = LD.sub(fix, h)
        if changed and out != h:
            # every block must still parse
            ok = all(_try(mm.group(2)) for mm in LD.finditer(out))
            if not ok:
                continue
            touched += 1
            if APPLY:
                logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
                open(p, 'w', encoding='utf-8').write(out)

print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
print('  files changed       : %d' % touched)
print('  addresses added     : %d  (area only: Banbury, Oxfordshire)' % addr_n)
print('  sameAs -> GBP added : %d' % same_n)
if logfh:
    logfh.close()
    print('  undo log: %s' % LOG)
