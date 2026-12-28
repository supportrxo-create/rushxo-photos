#!/bin/bash
# deploy HLT printable PDFs + share bar. usage: bash hltpdfdeploy1228.sh <sha>
set -e; S=$1; R=https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S
D=/docker/heathrowlicensedtaxis/html/tools/pdf; mkdir -p $D
for f in heathrow-taxi-fares-price-list heathrow-departure-checklist heathrow-arrivals-checklist heathrow-terminal-2-tick-sheet heathrow-terminal-3-tick-sheet heathrow-terminal-4-tick-sheet heathrow-terminal-5-tick-sheet heathrow-pickup-and-drop-off-worksheet closest-airport-to-london-venues; do
  curl -sfL $R/hltpdf/$f.pdf -o $D/$f.pdf; done
chmod 644 $D/*.pdf; ls -l $D | wc -l
cd /root/px; curl -sfL $R/tools-hlttools1228.py -o hlttools1228.py; curl -sfL $R/tools-hlttools2-1228.py -o hlttools2-1228.py
python3 hlttools1228.py --apply > /root/px/hltpdf1228.log 2>&1; python3 hlttools2-1228.py --apply >> /root/px/hltpdf1228.log 2>&1
tail -2 /root/px/hltpdf1228.log; grep -c 'class="share' /docker/heathrowlicensedtaxis/html/tools/*/index.html /docker/heathrowlicensedtaxis/html/tools/*.html | tr '\n' ' '; echo
for u in tools/pdf/heathrow-taxi-fares-price-list.pdf tools/pdf/heathrow-terminal-5-tick-sheet.pdf tools/data/heathrow-taxi-fares.csv tools/ tools/heathrow-taxi-cost-calculator.html tools/heathrow-terminal-tick-sheets/; do
  echo "$(curl -s -o /dev/null -w '%{http_code} %{content_type}' "https://heathrowlicensedtaxis.co.uk/$u?v=$RANDOM") $u"; done
