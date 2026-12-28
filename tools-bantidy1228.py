#!/usr/bin/env python3
"""Make the new Banbury section complementary to the one already on the page:
drop the villages already listed, retitle so it doesn't read as a repeat."""
import re,sys,glob
APPLY='--apply' in sys.argv
R='/docker/banburytaxis/site'
DUPES=['Adderbury','Bloxham','Middleton Cheney']   # already listed on the page
n=0
for f in glob.glob(R+'/**/*.html',recursive=True):
    if '/bak' in f or '.bak' in f: continue
    s=open(f,encoding='utf-8',errors='replace').read()
    if '<!--banlocal1228-->' not in s: continue
    o=s
    s=s.replace('<h2>Where we cover around Banbury</h2>',
                '<h2>Postcode areas and outlying villages</h2>')
    s=s.replace('<p>Villages and settlements we regularly cover around the town:</p>',
                '<p>Beyond the main villages listed above, we also cover these outlying settlements:</p>')
    for d in DUPES:
        s=s.replace(f'<li>{d}</li>','')
    if s!=o:
        n+=1
        if APPLY: open(f,'w',encoding='utf-8').write(s)
print('pages tidied',n,'APPLIED' if APPLY else 'DRY')
