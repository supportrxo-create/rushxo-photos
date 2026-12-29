#!/usr/bin/env python3
"""Banbury: airport routes move to the engine's recognised-airport price.

Owner's call ("cheaper"): where the fare engine recognises the airport, the
+10% unpopular-route markup comes off and the real airport extras go on, which
lands lower. Both directions of each route change together, so the site never
shows two prices for the same journey.

Routes whose airport the engine does NOT recognise (airportOf() is null, e.g.
Birmingham) are left exactly as they are: for those the engine cannot price the
drop-off charge the current figure includes, so lowering them would be a guess.
"""
import os, re, sys, json, subprocess, html as H

ROOT = '/docker/banburytaxis/site'
LOG = '/root/px/bancheap1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
SKIPD = {'booking-logs', 'node_modules', '.git', 'backups-seo-20261202', 'old-root-files'}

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

def read(p):
    return open(p, encoding='utf-8', errors='replace').read()

def plain(h):
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', t)))

def pretty(base):
    small = {'on', 'the', 'in', 'upon', 'under', 'of', 'and'}
    return ' '.join(w if (w in small and i) else w.capitalize()
                    for i, w in enumerate(base.split('-')))

# gather every airport-looking forward route with its miles and current fare
routes = {}
for slug in sorted(os.listdir(ROOT)):
    if not (slug.startswith('banbury-to-') and slug.endswith('-taxi')):
        continue
    f = os.path.join(ROOT, slug, 'index.html')
    if not os.path.exists(f):
        continue
    base = slug[len('banbury-to-'):-len('-taxi')]
    if 'airport' not in base and base not in ('heathrow', 'gatwick', 'stansted', 'luton'):
        continue
    t = plain(read(f))
    mi = re.search(r'([0-9]+(?:\.[0-9]+)?)\s*miles', t)
    cur = None
    for m in re.finditer(r'£\s?([0-9]{2,4})', t):
        c = t[max(0, m.start() - 90):m.end() + 40].lower()
        if any(k in c for k in ('congestion', 'ulez', 'parking')):
            continue
        cur = m.group(1); break
    if mi:
        routes[base] = {'fwd': slug, 'miles': float(mi.group(1)),
                        'name': pretty(base), 'cur': cur}

# one node call: recognised-airport price for each
js = '''
const F=require('/docker/banburytaxis/booking-data/fare-engine.js');
const R=%s, when=new Date('2026-07-15T10:00:00'), out={};
for(const k in R){
  const a=F.airportOf(R[k].name);
  if(!a) { out[k]={rec:null}; continue; }
  out[k]={rec:Math.round(F.price('Saloon',R[k].miles,'Banbury',R[k].name,false,when).total),code:a.code};
}
console.log(JSON.stringify(out));
''' % json.dumps(routes)
r = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=120)
eng = json.loads(r.stdout)

# decide the changes
changes = []   # (base, old, new)
for base, info in sorted(routes.items()):
    e = eng.get(base, {})
    if not e.get('rec'):
        print('  leave (engine does not recognise): %-28s stays £%s' % (base, info['cur'] or '-'))
        continue
    old, new = info['cur'], str(e['rec'])
    if not old:
        print('  leave (no current fare found)    : %-28s' % base)
        continue
    if int(new) >= int(old):
        print('  leave (engine not cheaper)       : %-28s £%s vs engine £%s' % (base, old, new))
        continue
    changes.append((base, old, new))
    print('  CHANGE %-30s £%s -> £%s  (%s, %.0f mi)' % (base, old, new, e['code'], info['miles']))

# apply: replace the exact old fare on the forward page and its reverse page
logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
files_changed = occ_total = 0
for base, old, new in changes:
    cands = [routes[base]['fwd'],
             '%s-to-banbury-taxi' % base,
             '%s-to-banbury-taxi' % base.replace('-airport', '')]
    for slug in dict.fromkeys(cands):
        f = os.path.join(ROOT, slug, 'index.html')
        if not os.path.exists(f):
            continue
        h = read(f)
        occ = h.count('£' + old) + h.count('&#163;' + old)
        if not occ:
            continue
        out = h.replace('£' + old, '£' + new).replace('&#163;' + old, '&#163;' + new)
        files_changed += 1; occ_total += occ
        print('    %-44s %d occurrence(s) of £%s -> £%s' % (slug, occ, old, new))
        if APPLY:
            logfh.write(json.dumps({'p': f, 'o': h}) + '\n'); logfh.flush()
            open(f, 'w', encoding='utf-8').write(out)

print('%s: %d routes repriced, %d files, %d occurrences'
      % ('APPLIED' if APPLY else 'DRY RUN', len(changes), files_changed, occ_total))
if logfh:
    logfh.close()
    print('undo log: %s' % LOG)
