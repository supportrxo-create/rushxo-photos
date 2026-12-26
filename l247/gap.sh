S=$(cat slugs.txt)
for r in /docker/lutontaxitransfers/html /docker/gatwick-airporttaxis/site /docker/getlondontransfer/html /docker/heathrowlicensedtaxis/html /docker/airporttaxihire/site /docker/banburytaxis/site /docker/taxionthego/html /docker/taxidoncaster/site /var/www/woodfordchauffeurcars.co.uk; do
  L=$(find $r -maxdepth 2 \( -name '*.html' -o -type d \) 2>/dev/null | sed 's#.*/##')
  have=0; miss=""
  for s in $S; do k=${s%-station}; if echo "$L" | grep -q -- "$k"; then have=$((have+1)); else miss="$miss $s"; fi; done
  echo "== $r have=$have missing=$(echo $miss | wc -w)"; echo "  $miss" | cut -c1-400
done
