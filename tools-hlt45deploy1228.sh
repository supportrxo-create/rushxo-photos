#!/bin/bash
# tools4 (with train hours) + tools5 + refresh links/menu/hub/taxi-vs-train. usage: bash hlt45deploy1228.sh <sha>
set -e; S=$1; R=https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S
cd /root/px; for f in tools-hlttools1228.py:hlttools1228.py tools-hlttools4-1228.py:hlttools4-1228.py tools-hlttools5-1228.py:hlttools5-1228.py tools-hltshow1228.py:hltshow1228.py hlthours1228.json:hlthours1228.json; do curl -sfL $R/${f%%:*} -o ${f##*:}; done
L=hlt45.log; : > $L
for s in hlttools5-1228 hlttools4-1228 hlttools1228 hlttools2-1228 hltpack1228 hltcheckin1228 hlttools3-1228 hltshow1228 hltfix1228; do python3 $s.py --apply >> $L 2>&1 || echo "FAIL $s" >> $L; done
grep -E "APPLIED|origins|link ->|menu updated|FAIL|Error|Traceback" $L | cut -c1-160
for u in tools/flights-to-heathrow-from/ tools/heathrow-step-free-access/ blog/heathrow-to-london-taxi-or-train/ tools/ ""; do echo "$(curl -s -o /dev/null -w '%{http_code}' "https://heathrowlicensedtaxis.co.uk/$u?v=$RANDOM") /$u"; done
