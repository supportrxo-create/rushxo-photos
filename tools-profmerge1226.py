#!/usr/bin/env python3
# Merge DeepSeek place-profile batches (/root/px/prof/*.json) into /root/px/place-profiles.json
import glob, json, re, sys
out = {}
for f in sorted(glob.glob('/root/px/prof/*.json')):
    t = open(f, encoding='utf-8', errors='replace').read().strip()
    t = re.sub(r'^```(?:json)?|```$', '', t, flags=re.M).strip()
    i, j = t.find('{'), t.rfind('}')
    try:
        d = json.loads(t[i:j + 1])
    except Exception as ex:
        print('BAD', f, ex); continue
    for k, v in d.items():
        if isinstance(v, dict) and v.get('overview'):
            out[k] = v
    print('OK', f, list(d))
json.dump(out, open('/root/px/place-profiles.json', 'w', encoding='utf-8'), ensure_ascii=False)
want = open('/root/px/places.txt').read().split() if len(sys.argv) < 2 else []
print('profiles', len(out), 'missing', [w for w in want if w not in out][:200])
