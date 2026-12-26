import json,re
P=json.load(open('/root/px/place-profiles.json'))
ADJ='premium luxury reliable affordable safe spacious value overnight seamless early-morning chauffeured round-the-clock economy budget-friendly comfortable dependable trusted professional distance-from express pre-booked direct punctual licensed hassle-free late-night swift convenient on-demand executive door-to-door check-a cheap fixed private'.split()
AL={'heathrow':'heathrow-airport','gatwick':'gatwick-airport','stansted':'stansted-airport','london-city':'london-city-airport','southend':'southend-airport','st-pancras':'st-pancras-international','london-paddington':'paddington-station','paddington':'paddington-station','london-kings-cross':'kings-cross-station','city':'city-of-london','london':'central-london'}
out=set()
for s in open('/root/px/need-glt.txt').read().split():
    t=s
    for _ in range(2):
        for a in ADJ:
            if t.startswith(a+'-'): t=t[len(a)+1:]
    t=re.sub(r'-(fixed|private|mercedes|airport-transfer)$','',t)
    t=AL.get(t,t)
    if t in P or t+'-airport' in P: continue
    if re.search(r'(how-do|train|driving|-by$|distance|closest|all-london|best-family|-long$)',t): continue
    out.add(t)
open('/root/px/need-glt2.txt','w').write(' '.join(sorted(out)))
print(len(out))
