#!/bin/bash
# deploy check-in times page + refreshed tool links. usage: bash hltcideploy1228.sh <sha>
set -e; S=$1; R=https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S
cd /root/px; for f in tools-hlttools1228.py:hlttools1228.py tools-hlttools2-1228.py:hlttools2-1228.py tools-hltpack1228.py:hltpack1228.py hltpack1228.json:hltpack1228.json tools-hltcheckin1228.py:hltcheckin1228.py hltcheckin1228.json:hltcheckin1228.json; do curl -sfL $R/${f%%:*} -o ${f##*:}; done
python3 hltcheckin1228.py --apply > hltci1228.log 2>&1; python3 hltpack1228.py --apply >> hltci1228.log 2>&1; python3 hlttools1228.py --apply >> hltci1228.log 2>&1; python3 hlttools2-1228.py --apply >> hltci1228.log 2>&1
grep -E "APPLIED|route pages|Error|Traceback|EXISTS" hltci1228.log | tr '\n' ' '; echo
H=/docker/heathrowlicensedtaxis/html; echo "check-in links: $(grep -l 'heathrow-check-in-times' $H/tools/*/index.html $H/tools/*.html | wc -l) tool pages, $(grep -l 'heathrow-check-in-times' $H/heathrow-to-*/index.html | wc -l) route pages"
grep -o '<h2[^>]*>[^<]*</h2>' $H/heathrow-terminals/index.html | head -20; grep -oi 'terminal [2-5][^<]\{0,80\}airline[^<]\{0,80\}' $H/heathrow-terminals/index.html | head -5; ls $H | grep -i -E 'terminal|transfer|connect|airline' | head -20
for u in tools/heathrow-check-in-times/ tools/heathrow-hand-luggage-rules/; do echo "$(curl -s -o /dev/null -w '%{http_code}' "https://heathrowlicensedtaxis.co.uk/$u?v=$RANDOM") $u"; done
