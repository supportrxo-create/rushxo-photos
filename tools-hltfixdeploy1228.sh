#!/bin/bash
# fixes + tools4 + refresh hub/menu. usage: bash hltfixdeploy1228.sh <sha>
set -e; S=$1; R=https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S
cd /root/px; for f in tools-hlttools1228.py:hlttools1228.py tools-hlttools4-1228.py:hlttools4-1228.py tools-hltshow1228.py:hltshow1228.py tools-hltfix1228.py:hltfix1228.py; do curl -sfL $R/${f%%:*} -o ${f##*:}; done
L=hltfix1228.log; : > $L
python3 hltfix1228.py --apply >> $L 2>&1 || echo "FAIL fix" >> $L
for s in hlttools4-1228 hlttools1228 hlttools2-1228 hltpack1228 hltcheckin1228 hlttools3-1228 hltshow1228 hltfix1228; do python3 $s.py --apply >> $L 2>&1 || echo "FAIL $s" >> $L; done
grep -E "APPLIED|light|moved|menu|backup|FAIL|Error|Traceback" $L | cut -c1-160
H=/docker/heathrowlicensedtaxis/html; grep -o 'id="seo-lhr-terminal-cta"[^>]*' $H/blog/which-heathrow-terminal/index.html | cut -c1-120; grep -o 'nav-tools1228"><a href="/tools/">[A-Za-z ]*' $H/index.html; python3 -c "s=open('$H/index.html').read();print('boast after hero:', s.find('id=\"boast1225\"')>s.find('class=\"hero\"'))"
for u in "" tools/ tools/heathrow-step-free-access/ tools/flying-with-pets-heathrow/ tools/pre-book-heathrow-taxi-from-abroad/ blog/which-heathrow-terminal/; do echo "$(curl -s -o /dev/null -w '%{http_code}' "https://heathrowlicensedtaxis.co.uk/$u?v=$RANDOM") /$u"; done
