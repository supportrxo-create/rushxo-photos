import re, glob, os
R = '/docker/lutontaxi247/html'
for d in sorted(glob.glob(R + '/luton-airport-to-*-taxi')):
    h = open(d + '/index.html', encoding='utf-8').read()
    t = re.sub(r'<[^>]+>', ' ', h)
    m = re.search(r'(\d+)\s*mi\s+Road', t)
    tm = re.search(r'~?\s*([^<>]{3,30}?)\s+Typical journey', t)
    rows = re.findall(r'(Saloon|Estate|Executive|MPV|V-Class|9-Seater|16-Seater)\s[^£]{0,40}?from\s*£(\d+)', t)
    seen = {}
    for v, p in rows: seen.setdefault(v, p)
    print(m.group(1) if m else '?', '|', tm.group(1).strip() if tm else '?', '|', ' '.join(f'{k}={v}' for k, v in seen.items()), '|', os.path.basename(d)[17:-5])
