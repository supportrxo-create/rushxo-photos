#!/bin/bash
# deploy hand luggage page + PDF + refreshed tool links. usage: bash hltpackdeploy1228.sh <sha>
set -e; S=$1; R=https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S
D=/docker/heathrowlicensedtaxis/html/tools/pdf; mkdir -p $D
curl -sfL $R/hltpdf/heathrow-hand-luggage-rules-and-packing-list.pdf -o $D/heathrow-hand-luggage-rules-and-packing-list.pdf; chmod 644 $D/*.pdf
cd /root/px; for f in tools-hlttools1228.py:hlttools1228.py tools-hlttools2-1228.py:hlttools2-1228.py tools-hltpack1228.py:hltpack1228.py hltpack1228.json:hltpack1228.json; do curl -sfL $R/${f%%:*} -o ${f##*:}; done
python3 hltpack1228.py --apply > /root/px/hltpack1228.log 2>&1; python3 hlttools1228.py --apply >> /root/px/hltpack1228.log 2>&1; python3 hlttools2-1228.py --apply >> /root/px/hltpack1228.log 2>&1
grep -E "APPLIED|route pages|link box|Error|Traceback" /root/px/hltpack1228.log | tr '\n' ' '; echo
H=/docker/heathrowlicensedtaxis/html; echo "luggage links: $(grep -l 'heathrow-hand-luggage-rules' $H/tools/*/index.html $H/tools/*.html | wc -l) tool pages, $(grep -l 'hlttoolsbox1228' $H/heathrow-to-*/index.html 2>/dev/null | wc -l) route pages"
for u in tools/heathrow-hand-luggage-rules/ tools/pdf/heathrow-hand-luggage-rules-and-packing-list.pdf tools/ heathrow-to-acton/ heathrow-terminals/; do echo "$(curl -s -o /dev/null -w '%{http_code}' "https://heathrowlicensedtaxis.co.uk/$u?v=$RANDOM") $u"; done
