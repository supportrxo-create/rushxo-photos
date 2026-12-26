#!/usr/bin/env python3
# Merge DeepSeek place-profile batches (/root/px/prof/*.json) into /root/px/place-profiles.json
import glob, json, re, sys
def balance(t):
    out=[]; st=[]; ins=False; esc=False
    for ch in t:
        if ins:
            out.append(ch)
            if esc: esc=False
            elif ch=='\\': esc=True
            elif ch=='"': ins=False
            continue
        if ch=='"': ins=True
        elif ch in '[{': st.append(ch)
        elif ch in ']}':
            if not st: continue
            top = st.pop()
            out.append(']' if top == '[' else '}')
            continue
        out.append(ch)
    while st: out.append(']' if st.pop()=='[' else '}')
    return ''.join(out)
out = {}
for f in sorted(glob.glob('/root/px/prof/*.json')):
    t = open(f, encoding='utf-8', errors='replace').read().strip()
    t = re.sub(r'^```(?:json)?|```$', '', t, flags=re.M).strip()
    i, j = t.find('{'), t.rfind('}')
    t = t[i:j + 1]
    d = None
    for cand in (t, balance(t), re.sub(r'"\]\}\}(,"[a-z0-9-]+":\{"overview")', r'"]]}\1', re.sub(r'"\]\}\}\}$', '"]]}}', t))):
        try:
            d = json.loads(cand); break
        except Exception as ex:
            err = ex
    if d is None or len(d) < len(re.findall(r'"[a-z0-9-]+":\{"overview"', t)):
        d = {}
        ms = list(re.finditer(r'"([a-z0-9-]+)":\{"overview"', t))
        for k, m in enumerate(ms):
            seg = t[m.end() - len('{"overview"'):(ms[k + 1].start() if k + 1 < len(ms) else len(t))].rstrip().rstrip(',')
            try:
                d[m.group(1)] = json.JSONDecoder().raw_decode(balance(seg))[0]
            except Exception as ex:
                print('BADSEG', f, m.group(1), ex)
    if not d:
        print('BAD', f); continue
    for k, v in d.items():
        if isinstance(v, dict) and v.get('overview'):
            fq = v.get('faqs') or []
            flat = []
            for x in fq:
                flat.extend(x if isinstance(x, list) else [x])
            flat = [x for x in flat if isinstance(x, str)]
            v['faqs'] = [[flat[i], flat[i + 1]] for i in range(0, len(flat) - 1, 2) if flat[i].strip().endswith('?')]
            out[k] = v
    print('OK', f, list(d))
json.dump(out, open('/root/px/place-profiles.json', 'w', encoding='utf-8'), ensure_ascii=False)
want = open('/root/px/places.txt').read().split() if len(sys.argv) < 2 else []
print('profiles', len(out), 'missing', [w for w in want if w not in out][:200])
