#!/usr/bin/env bash
set -euo pipefail

# Requires: jq, node (or python3). Uses a tiny inline Node script for templating.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA="$ROOT/data/boroughs.json"
TPL="$ROOT/templates/borough.html"

node - "$DATA" "$TPL" "$ROOT" <<'NODE'
const fs = require('fs');
const path = require('path');

const [, , dataPath, tplPath, outDir] = process.argv;
const data = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
const tpl = fs.readFileSync(tplPath, 'utf8');

const esc = (s) => String(s)
  .replace(/&/g, '&amp;')
  .replace(/</g, '&lt;')
  .replace(/>/g, '&gt;')
  .replace(/"/g, '&quot;');

const boroughGrid = (currentSlug) => data.boroughs.map(b => {
  const cls = b.slug === currentSlug ? ' class="current"' : '';
  return `<li><a href="${b.slug}-transfers.html"${cls}>${esc(b.name)}</a></li>`;
}).join('\n');

data.boroughs.forEach((b) => {
  const airportRows = b.airports.map(a =>
    `<tr><td>${esc(a.name)} (${a.code})</td><td>${a.miles} mi</td><td>${esc(a.time)}</td><td class="price">£${a.fare}</td></tr>`
  ).join('\n');

  const routeCards = b.routes.map(r =>
    `<div class="card"><h3>${esc(r.from)}</h3><p>Fixed fare from <strong>£${r.price}</strong> · approx. ${esc(r.time)}</p></div>`
  ).join('\n');

  const jsonLd = JSON.stringify({
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Service",
        "name": `${b.name} Taxi & Chauffeur Transfers`,
        "provider": { "@type": "LocalBusiness", "name": "Rushxo", "url": data.site.url },
        "areaServed": { "@type": "AdministrativeArea", "name": b.name },
        "offers": {
          "@type": "Offer",
          "priceCurrency": "GBP",
          "price": b.startPrice,
          "url": `${data.site.url}/${b.slug}-transfers.html`
        }
      },
      {
        "@type": "FAQPage",
        "mainEntity": [
          {
            "@type": "Question",
            "name": `How much is a taxi from ${b.name} to Heathrow Airport?`,
            "acceptedAnswer": { "@type": "Answer", "text": `Fixed fares from ${b.name} to Heathrow start at £${b.airports.find(a=>a.code==='LHR')?.fare ?? b.startPrice}, including flight tracking and meet & greet.` }
          },
          {
            "@type": "Question",
            "name": `Are Rushxo drivers TfL-licensed in ${b.name}?`,
            "acceptedAnswer": { "@type": "Answer", "text": `Yes. Every Rushxo chauffeur is TfL-licensed private hire, fully insured, and operates 24/7 across ${b.name}.` }
          }
        ]
      }
    ]
  }, null, 2);

  const replacements = {
    '{{TITLE}}': `${b.name} transfers Taxi from £${b.startPrice} | Fixed Price Transfer | Rushxo`,
    '{{DESC}}': `${b.intro}`,
    '{{CANONICAL}}': `${data.site.url}/${b.slug}-transfers.html`,
    '{{BOROUGH_NAME}}': b.name,
    '{{BOROUGH_UPPER}}': b.upper,
    '{{SLUG}}': b.slug,
    '{{START_PRICE}}': b.startPrice,
    '{{INTRO}}': b.intro,
    '{{LOCAL_COPY}}': b.localCopy,
    '{{POSTCODES}}': b.postcodes.join(', '),
    '{{STATIONS}}': b.stations.join(', '),
    '{{LANDMARKS}}': b.landmarks.join(', '),
    '{{AIRPORT_ROWS}}': airportRows,
    '{{ROUTE_CARDS}}': routeCards,
    '{{BOROUGH_GRID}}': boroughGrid(b.slug),
    '{{JSON_LD}}': `<script type="application/ld+json">${jsonLd}</script>`
  };

  let html = tpl;
  for (const [k, v] of Object.entries(replacements)) {
    html = html.split(k).join(v);
  }

  const file = path.join(outDir, `${b.slug}-transfers.html`);
  fs.writeFileSync(file, html);
  console.log(`✔ ${b.slug}-transfers.html`);
});
NODE

# Generate sitemap
node - "$DATA" "$ROOT/sitemap.xml" <<'NODE'
const fs = require('fs');
const [, , dataPath, outPath] = process.argv;
const data = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
const urls = [
  { loc: `${data.site.url}/`, pri: '1.0' },
  ...data.boroughs.map(b => ({ loc: `${data.site.url}/${b.slug}-transfers.html`, pri: '0.8' }))
];
const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.map(u => `  <url><loc>${u.loc}</loc><priority>${u.pri}</priority></url>`).join('\n')}
</urlset>
`;
fs.writeFileSync(outPath, xml);
console.log('✔ sitemap.xml');
NODE