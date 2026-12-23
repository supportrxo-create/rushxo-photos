#!/usr/bin/env bash
set -euo pipefail

declare -A BOROUGHS=(
  ["barnet"]="Barnet|£110"
  ["barking-and-dagenham"]="Barking and Dagenham|£105"
  ["bexley"]="Bexley|£115"
  ["brent"]="Brent|£110"
  ["bromley"]="Bromley|£115"
  ["camden"]="Camden|£110"
  ["croydon"]="Croydon|£112"
  ["ealing"]="Ealing|£110"
  ["enfield"]="Enfield|£115"
  ["greenwich"]="Greenwich|£112"
  ["hackney"]="Hackney|£110"
  ["haringey"]="Haringey|£112"
  ["harrow"]="Harrow|£115"
  ["havering"]="Havering|£120"
  ["hillingdon"]="Hillingdon|£115"
  ["hounslow"]="Hounslow|£110"
  ["islington"]="Islington|£110"
  ["city-of-london"]="City of London|£110"
  ["hammersmith-and-fulham"]="Hammersmith and Fulham|£110"
  ["kensington-and-chelsea"]="Kensington and Chelsea|£112"
  ["kingston-upon-thames"]="Kingston upon Thames|£120"
  ["lambeth"]="Lambeth|£110"
  ["lewisham"]="Lewisham|£117"
  ["merton"]="Merton|£115"
  ["newham"]="Newham|£110"
  ["redbridge"]="Redbridge|£112"
  ["richmond-upon-thames"]="Richmond upon Thames|£118"
  ["southwark"]="Southwark|£110"
  ["sutton"]="Sutton|£118"
  ["tower-hamlets"]="Tower Hamlets|£110"
  ["waltham-forest"]="Waltham Forest|£112"
  ["wandsworth"]="Wandsworth|£110"
  ["westminster"]="Westminster|£110"
)

for slug in "${!BOROUGHS[@]}"; do
  IFS='|' read -r name price <<< "${BOROUGHS[$slug]}"
  upper=$(echo "$name" | tr '[:lower:]' '[:upper:]')

  sed \
    -e "s|{{BOROUGH_NAME}}|${name}|g" \
    -e "s|{{BOROUGH_UPPER}}|${upper}|g" \
    -e "s|{{START_PRICE}}|${price#£}|g" \
    template.html > "${slug}-transfers.html"

  echo "Created ${slug}-transfers.html (${name})"
done