#!/bin/bash
# Backup each site, checking exit codes. Usage: bak1228.sh <tag>
TAG=${1:-snap}; OUT=/root/px/bak1228; mkdir -p $OUT; FAIL=0
for d in /docker/heathrowlicensedtaxis/html /docker/gatwick-airporttaxis/site \
         /docker/lutontaxitransfers/html /docker/lutontaxi247/html \
         /docker/getlondontransfer/html /var/www/woodfordchauffeurcars.co.uk \
         /var/www/rushxo.co.uk /var/www/taxionthego.co.uk; do
  [ -d "$d" ] || continue
  n=$(echo "$d" | sed 's#^/##; s#/#-#g')
  f="$OUT/${TAG}-${n}.tar.gz"
  if tar czf "$f" -C "$d" --exclude='*.tar.gz' . 2>/dev/null; then
    echo "OK   $(du -h "$f" | cut -f1)  $f"
  else
    echo "FAIL $d"; FAIL=1
  fi
done
exit $FAIL
