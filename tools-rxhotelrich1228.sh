#!/bin/bash
S=$1; cd /root/px
for f in tools-rxhotelrich1228.py tools-rxhotels1228.json tools-rxairports1228.json; do
  curl -fsSL https://raw.githubusercontent.com/supportrxo-create/rushxo-photos/$S/$f -o ${f#tools-} || exit 1
done
mkdir -p bak1228 && tar czf bak1228/rxhotels-$(date +%s).tar.gz -C /var/www/rushxo.co.uk $(cd /var/www/rushxo.co.uk; ls *hotels*taxi*.html)
python3 rxhotelrich1228.py $2
