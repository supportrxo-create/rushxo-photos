/* Build missing Gatwick<->town directions using miles harvested from the site's
   own pages and the approved fare engine. [--apply] */
const fs=require('fs'),p=require('path');
const APPLY=process.argv.includes('--apply');
const FARE=require('/docker/gatwick-airporttaxis/booking-data/fare-engine.js');
const ROOT='/docker/gatwick-airporttaxis/site';
const MILES=JSON.parse(fs.readFileSync('/root/px/gattownmiles.json','utf8'));
const LGW='Gatwick Airport RH6 0NP';
const VEH=[['Saloon','Up to 3 passengers, 2 cases'],['MPV','Up to 5 passengers, 4 cases'],
           ['Executive','Up to 3 passengers, 2 cases, executive car'],['9 Seater','Up to 8 passengers, 8 cases']];
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const title=s=>s.split('-').map(w=>w.length<=2&&w!=='st'?w.toUpperCase():w[0].toUpperCase()+w.slice(1)).join(' ');
const donor=fs.readFileSync(p.join(ROOT,'gatwick-airport-to-guildford-taxi','index.html'),'utf8');
const CSS=fs.readFileSync(p.join(ROOT,'gatwick-airport-to-heathrow-airport-taxi','index.html'),'utf8')
            .match(/<style>[\s\S]*?<\/style>/)[0];
function rows(addr,mi){return VEH.map(([v,cap])=>{let t=null;try{t=Math.round(FARE.price(v,mi,LGW,addr,false,null).total);}catch(e){}return{v,cap,t};}).filter(r=>r.t&&isFinite(r.t));}
function table(rs){return '<div class="gwrap"><table class="gfare"><thead><tr><th scope="col">Vehicle</th><th scope="col">Capacity</th><th scope="col">Fixed fare from</th></tr></thead><tbody>'+
 rs.map(r=>`<tr><td data-l="Vehicle">${r.v}</td><td data-l="Capacity">${r.cap}</td><td data-l="Fixed fare from">&pound;${r.t}</td></tr>`).join('')+
 '</tbody></table></div><p class="gnote">The fare is agreed when you book and does not change afterwards.</p>';}
const towns=Object.keys(MILES);
function nearby(self){
  const i=towns.indexOf(self);
  const pick=towns.slice(i+1).concat(towns.slice(0,i)).slice(0,6);
  return '<ul class="glinks">'+pick.map(t=>`<li><a href="/gatwick-airport-to-${t}-taxi/">Gatwick to ${esc(title(t))}</a></li>`).join('')+'</ul>';
}
function main(nm,slug,mi,rs,toAirport){
  const h1=toAirport?`${nm} to Gatwick Airport Taxi`:`Gatwick Airport to ${nm} Taxi`;
  const dir=toAirport?`from ${nm} to Gatwick Airport`:`from Gatwick Airport to ${nm}`;
  const pick=toAirport
   ?`<h2>Picking you up in ${esc(nm)}</h2><p>Give us the pickup address and your flight time when you book. The driver arrives with time in hand and helps with the cases. If you are starting early, say so when you book.</p>`
   :`<h2>Meeting you in arrivals</h2><p>The driver meets you inside the terminal with a name board and helps with the luggage to the car. Flight tracking means a delayed landing moves the pickup rather than cancelling it.</p>`;
  return `<main id="top">${CSS}
<h1>${esc(h1)}</h1>
<p>Pre-booked private hire ${esc(dir)}, with the fare fixed when you book. The route is about <strong>${mi} miles</strong> by road.</p>
<div class="groute"><strong>Road distance:</strong> about ${mi} miles between ${esc(nm)} and Gatwick Airport.</div>
<p><a class="gcta" href="/book/">Get your fixed fare</a><a class="gcta alt" href="/tools/gatwick-transfer-price-calculator.html">Price another route</a></p>
<h2>Fixed fares ${esc(dir)}</h2>
${table(rs)}
${mi<=25?`<h2>Booking a local Gatwick transfer</h2>
<p>${esc(nm)} sits inside the airport's local catchment, so this is a short, direct run. Booking ahead fixes the price and means a car is allocated to you rather than joining a rank queue.</p>`
:mi<=60?`<h2>Booking this Gatwick transfer</h2>
<p>At about ${mi} miles, ${esc(nm)} is a regional run rather than a local hop. Booking ahead fixes the price and puts one car on the whole journey.</p>`
:`<h2>A long-distance Gatwick transfer</h2>
<p>At about ${mi} miles, ${esc(nm)} to Gatwick is a long-distance transfer. One car covers the whole route with no changes, and the fare is fixed before you travel rather than running on a meter.</p>`}
<ul><li>Fixed fare agreed at the time of booking.</li><li>Meet and greet in arrivals when you land.</li><li>Cars for groups and for larger luggage loads.</li></ul>
${pick}
<h2>Luggage and larger groups</h2>
<p>Tell us the number of passengers and cases when you book and the right vehicle is sent. If the party or the luggage will not fit a saloon, choose the MPV or the 9 seater above rather than splitting across two cars.</p>
<h2>Travelling with pets</h2>
<p>Pets are accepted. Let us know when you book so the right car and a suitable space are allocated.</p>
<h2>Other Gatwick routes</h2>
${nearby(slug)}
<p><a class="gcta" href="/book/">Book this transfer</a></p>
</main>`;
}
let made=0,skipped=0;const log=[];
for(const [slug,mi] of Object.entries(MILES)){
  const nm=title(slug), rs=rows(nm+', UK',mi);
  for(const toAirport of [false,true]){
    const url=toAirport?`${slug}-to-gatwick-airport-taxi`:`gatwick-airport-to-${slug}-taxi`;
    const dir=p.join(ROOT,url);
    if(fs.existsSync(p.join(dir,'index.html'))){skipped++;continue;}
    const low=rs.length?rs[0].t:null;
    const h1=toAirport?`${nm} to Gatwick Airport Taxi`:`Gatwick Airport to ${nm} Taxi`;
    let h=donor;
    h=h.replace(/<title>[\s\S]*?<\/title>/,`<title>${h1} | ${low?'From &pound;'+low+' | ':''}Gatwick Airport Taxis</title>`);
    h=h.replace(/<meta name="description" content="[\s\S]*?">/,`<meta name="description" content="${esc(`Pre-booked fixed-fare taxi ${toAirport?'from '+nm+' to Gatwick Airport':'from Gatwick Airport to '+nm}, about ${mi} miles by road.${low?' Fares from \u00a3'+low+'.':''} Meet and greet, flight tracking, cars for groups and luggage.`)}">`);
    h=h.replace(/<link rel="canonical" href="[^"]*">/,`<link rel="canonical" href="https://gatwick-airporttaxis.com/${url}/">`);
    h=h.replace(/<main id="top">[\s\S]*?<\/main>/,main(nm,slug,mi,rs,toAirport));
    if(APPLY){fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(p.join(dir,'index.html'),h);}
    made++; if(log.length<6)log.push(`${url}  ${mi}mi  from £${low}`);
  }
}
console.log('made',made,'skipped(existing)',skipped,APPLY?'APPLIED':'DRY');
log.forEach(l=>console.log('  ',l));
