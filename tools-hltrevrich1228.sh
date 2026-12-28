#!/bin/bash
S=$1; cd /root/px
curl -fsSL https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S/tools-hltrevrich1228.py -o hltrevrich1228.py
curl -fsSL https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S/tools-revrich1228.json -o revrich1228.json
mkdir -p /root/px/hlttools1228; tar czf /root/px/hlttools1228/revrich-$(date +%s).tar.gz -C /docker/heathrowlicensedtaxis/html $(cd /docker/heathrowlicensedtaxis/html; ls -d *-to-heathrow 2>/dev/null)
python3 hltrevrich1228.py $2
grep -c revrich1228 /docker/heathrowlicensedtaxis/html/york-to-heathrow/index.html
