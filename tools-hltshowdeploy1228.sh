#!/bin/bash
# deploy: toolkit design + mobile CSS on all tool pages, hub, homepage feature, Travel Tools menu, taxi vs train. usage: bash hltshowdeploy1228.sh <sha> [--apply]
set -e; S=$1; A=$2; R=https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S
cd /root/px; for f in tools-hlttools1228.py:hlttools1228.py tools-hlttools2-1228.py:hlttools2-1228.py tools-hltpack1228.py:hltpack1228.py tools-hltcheckin1228.py:hltcheckin1228.py tools-hlttools3-1228.py:hlttools3-1228.py tools-hltshow1228.py:hltshow1228.py; do curl -sfL $R/${f%%:*} -o ${f##*:}; done
L=hltshow1228.log; : > $L
if [ "$A" = "--apply" ]; then for s in hlttools1228 hlttools2-1228 hltpack1228 hltcheckin1228 hlttools3-1228; do python3 $s.py --apply >> $L 2>&1 || echo "FAIL $s" >> $L; done; fi
python3 hltshow1228.py $A >> $L 2>&1 || echo "FAIL show" >> $L
grep -E "APPLIED|DRY|WROTE|menu|backup|places|FAIL|Error|Traceback" $L | cut -c1-200
H=/docker/heathrowlicensedtaxis/html; echo "menu on $(grep -l 'nav-tools1228' $H/index.html $H/heathrow-to-acton/index.html $H/tools/index.html 2>/dev/null | wc -l)/3 samples; homepage toolkit: $(grep -c 'id=\"travel-toolkit\"' $H/index.html)"
for u in "" tools/ blog/heathrow-to-london-taxi-or-train/ tools/heathrow-check-in-times/; do echo "$(curl -s -o /dev/null -w '%{http_code}' "https://heathrowlicensedtaxis.co.uk/$u?v=$RANDOM") /$u"; done
