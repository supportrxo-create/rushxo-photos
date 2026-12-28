#!/bin/bash
# deploy HLT tools set 3 + terminal finder + refreshed links. usage: bash hlt3deploy1228.sh <sha>
set -e; S=$1; R=https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S
cd /root/px; for f in tools-hlttools1228.py:hlttools1228.py tools-hlttools2-1228.py:hlttools2-1228.py tools-hltpack1228.py:hltpack1228.py hltpack1228.json:hltpack1228.json tools-hltcheckin1228.py:hltcheckin1228.py hltcheckin1228.json:hltcheckin1228.json tools-hlttools3-1228.py:hlttools3-1228.py hltterminals1228.json:hltterminals1228.json hltbags1228.json:hltbags1228.json; do curl -sfL $R/${f%%:*} -o ${f##*:}; done
L=hlt3_1228.log; : > $L
for s in hlttools3-1228 hltcheckin1228 hltpack1228 hlttools1228 hlttools2-1228; do python3 $s.py --apply >> $L 2>&1 || echo "FAIL $s" >> $L; done
grep -E "APPLIED|airports with|day trips|terminal finder|CHECK|FAIL|Error|Traceback|EXISTS|osrm" $L | cut -c1-230
H=/docker/heathrowlicensedtaxis/html; echo "tool pages linking splitter: $(grep -l 'heathrow-taxi-fare-splitter' $H/tools/*/index.html $H/tools/*.html | wc -l); route pages with planner link: $(grep -l 'heathrow-connection-planner' $H/heathrow-to-*/index.html | wc -l)"
for u in tools/heathrow-connection-planner/ tools/heathrow-airline-baggage-allowance/ tools/heathrow-taxi-fare-splitter/ tools/day-trips-from-heathrow/ blog/which-heathrow-terminal/ tools/; do echo "$(curl -s -o /dev/null -w '%{http_code}' "https://heathrowlicensedtaxis.co.uk/$u?v=$RANDOM") $u"; done
