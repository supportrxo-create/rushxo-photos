/* Build Gatwick route pages on gatwick-airporttaxis.com from real road miles
   and the approved fare engine. Both directions. Skips slugs that exist. */
const fs=require('fs'),p=require('path');
const ROOT='/docker/gatwick-airporttaxis/site';
const APPLY=process.argv.includes('--apply');
const FARE=require('/docker/gatwick-airporttaxis/booking-data/fare-engine.js');
const MAP=JSON.parse(fs.readFileSync('/root/px/gatmap1228.json','utf8'));
const d=JSON.parse(fs.readFileSync('/docker/getlondontransfer/html/rxfw-miles.json','utf8'));
const ids=d.ids,n=d.n,buf=Buffer.from(d.d,'base64');
const vals=[];for(let i=0;i+1<buf.length;i+=2)vals.push(buf.readUInt16LE(i));
const M={};let k=0;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){M[i+'_'+j]=M[j+'_'+i]=vals[k++];}
const milesOf=id=>{const i=ids.indexOf('lgw'),j=ids.indexOf(id);return i<0||j<0?null:M[i+'_'+j]/10;};
const LGW='Gatwick Airport RH6 0NP';
const VEH=[['Saloon','Up to 3 passengers, 2 cases'],['MPV','Up to 5 passengers, 4 cases'],
           ['Executive','Up to 3 passengers, 2 cases, executive car'],['9 Seater','Up to 8 passengers, 8 cases']];
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const donor=fs.readFileSync(p.join(ROOT,'gatwick-airport-to-guildford-taxi','index.html'),'utf8');

function fares(addr,mi){
  return VEH.map(([v,cap])=>{
    let t=null; try{t=Math.round(FARE.price(v,mi,LGW,addr,false,null).total);}catch(e){}
    return {v,cap,t};
  }).filter(r=>r.t&&isFinite(r.t));
}
function fareTable(rows){
  if(!rows.length)return '<p class="gq">Fare quoted when you book.</p>';
  return '<div class="gwrap"><table class="gfare"><thead><tr><th scope="col">Vehicle</th>'+
    '<th scope="col">Capacity</th><th scope="col">Fixed fare from</th></tr></thead><tbody>'+
    rows.map(r=>`<tr><td data-l="Vehicle">${r.v}</td><td data-l="Capacity">${r.cap}</td>`+
      `<td data-l="Fixed fare from">&pound;${r.t}</td></tr>`).join('')+
    '</tbody></table></div><p class="gnote">The fare is agreed when you book and does not change afterwards.</p>';
}
const CAT={
 airport:{h:'Airport to airport',b:nm=>`<p>Connecting between Gatwick and ${nm} is a single booked car rather than two separate trips with luggage in between. Give us the flight number for the arriving flight and the driver follows it, so a delay moves the pickup rather than costing you the ride.</p><ul><li>Meet and greet in the arrivals hall, with the driver watching the flight.</li><li>One car for the whole party, with room for cases.</li><li>Fixed fare agreed at the time of booking.</li></ul>`},
 station:{h:'Airport to station',b:nm=>`<p>Door to door from Gatwick to ${nm} means your luggage stays in the car. Tell us which entrance suits you and the driver sets down there, which matters at a terminus where the taxi rank and the forecourt are on different sides.</p><ul><li>Set-down at the entrance you name, not the nearest rank.</li><li>Help with cases from the car to the concourse.</li><li>Fixed fare agreed at the time of booking.</li></ul>`},
 district:{h:'Airport to central London',b:nm=>`<p>From Gatwick into ${nm}, a pre-booked car takes you to the door. Give the full address with the postcode when you book and the driver sets down there.</p><ul><li>Meet and greet in arrivals with a name board.</li><li>Cars sized for the party and the cases.</li><li>Fixed fare agreed at the time of booking.</li></ul><p>Where the destination falls inside the Congestion Charge zone, the charge is already inside the fare you are quoted.</p>`},
 port:{h:'Airport to cruise port',b:nm=>`<p>Cruise departures run to a fixed boarding window, so the pickup from Gatwick to ${nm} is booked around your check-in time rather than your flight landing. Tell us the boarding time when you book.</p><ul><li>Luggage-first vehicle choice, because cruise cases are larger.</li><li>Set-down at the terminal building, not the car park.</li><li>Fixed fare agreed at the time of booking.</li></ul>`},
 venue:{h:'Airport to venue',b:nm=>`<p>For ${nm}, the set-down point depends on what is on that day, so tell us the event when you book and the driver uses the approach that is open.</p><ul><li>Set-down as close as the stewarding allows on the day.</li><li>Room for the party and the bags in one car.</li><li>Fixed fare agreed at the time of booking.</li></ul>`},
 city:{h:'Long-distance transfer',b:nm=>`<p>Gatwick to ${nm} is a long-distance run, and a booked car is one vehicle the whole way, with no changes and no luggage limits beyond the car you choose.</p><ul><li>Flight tracking, so a late arrival moves the pickup.</li><li>A vehicle chosen for the distance and the luggage.</li><li>Fixed fare agreed at the time of booking.</li></ul>`},
 town:{h:'Airport to town',b:nm=>`<p>From Gatwick to ${nm}, the car is booked ahead and waits for you, so there is no queue at the rank when you land.</p><ul><li>Meet and greet in arrivals.</li><li>Cars for groups and for larger luggage loads.</li><li>Fixed fare agreed at the time of booking.</li></ul>`}
};
const CSS=`<style>
.gwrap{overflow-x:auto;margin:1rem 0}
.gfare{width:100%;border-collapse:collapse;font-size:1rem}
.gfare th,.gfare td{padding:.6rem .7rem;border-bottom:1px solid #d8dde3;text-align:left}
.gfare thead th{background:#10395c;color:#fff;font-weight:600}
.gfare tbody tr:nth-child(even){background:#f4f7fa}
.gnote{font-size:.92rem;color:#4a5560;margin:.4rem 0 1.2rem}
.groute{background:#eef4fa;border-left:4px solid #10395c;padding:.85rem 1rem;margin:1rem 0;border-radius:4px}
.gcta{display:inline-block;background:#f5a623;color:#15232e;font-weight:700;padding:.8rem 1.5rem;border-radius:6px;text-decoration:none;margin:.5rem .4rem .5rem 0}
.gcta.alt{background:#10395c;color:#fff}
.glinks{display:flex;flex-wrap:wrap;gap:.5rem;padding:0;list-style:none;margin:.8rem 0}
.glinks li a{display:inline-block;background:#f4f7fa;border:1px solid #d8dde3;border-radius:999px;padding:.35rem .85rem;text-decoration:none;font-size:.92rem;color:#10395c}
@media(max-width:600px){
 .gfare thead{display:none}
 .gfare,.gfare tbody,.gfare tr,.gfare td{display:block;width:100%}
 .gfare tr{border:1px solid #d8dde3;border-radius:6px;margin-bottom:.7rem;padding:.3rem}
 .gfare td{border:0;padding:.4rem .6rem;display:flex;justify-content:space-between;gap:1rem}
 .gfare td::before{content:attr(data-l);font-weight:600;color:#10395c}
 .gcta{display:block;text-align:center;margin:.5rem 0}
}</style>`;

function related(selfSlug,cat){
  const pool=Object.entries(MAP).filter(([id,v])=>v[3]===cat&&v[1]!==selfSlug).slice(0,6);
  if(pool.length<3){
    for(const [id,v] of Object.entries(MAP)){if(pool.length>=6)break;if(v[1]!==selfSlug&&!pool.find(x=>x[1][1]===v[1]))pool.push([id,v]);}
  }
  return '<ul class="glinks">'+pool.map(([id,v])=>
    `<li><a href="/gatwick-airport-to-${v[1]}-taxi/">Gatwick to ${esc(v[0])}</a></li>`).join('')+'</ul>';
}
function buildMain(nm,slug,cat,mi,via,rows,toAirport){
  const c=CAT[cat]||CAT.town;
  const h1=toAirport?`${nm} to Gatwick Airport Taxi`:`Gatwick Airport to ${nm} Taxi`;
  const dirA=toAirport?`from ${nm} to Gatwick Airport`:`from Gatwick Airport to ${nm}`;
  const pick=toAirport
    ?`<h2>Picking you up</h2><p>Give us the pickup address and your flight time when you book. The driver arrives with time in hand for the run to the airport and helps with the cases.</p>`
    :`<h2>Meeting you in arrivals</h2><p>The driver meets you inside the terminal with a name board and helps with the luggage to the car. Flight tracking means a delayed landing moves the pickup rather than cancelling it.</p>`;
  return `<main id="top">${CSS}
<h1>${esc(h1)}</h1>
<p>Pre-booked private hire ${esc(dirA)}, with the fare fixed when you book. The route is about <strong>${mi} miles</strong> by road.</p>
<div class="groute"><strong>Route:</strong> ${esc(via)}. Road distance ${mi} miles.</div>
<p><a class="gcta" href="/book/">Get your fixed fare</a><a class="gcta alt" href="/tools/gatwick-transfer-price-calculator.html">Price another route</a></p>
<h2>Fixed fares ${esc(dirA)}</h2>
${fareTable(rows)}
<h2>${esc(c.h)}</h2>
${c.b(esc(nm))}
${pick}
<h2>Luggage and larger groups</h2>
<p>Tell us the number of passengers and cases when you book and the right vehicle is sent. If the party or the luggage will not fit a saloon, choose the MPV or the 9 seater above rather than splitting across two cars.</p>
<h2>Travelling with pets</h2>
<p>Pets are accepted. Let us know when you book so the right car and a suitable space are allocated.</p>
<h2>Other Gatwick routes</h2>
${related(slug,cat)}
<p><a class="gcta" href="/book/">Book this transfer</a></p>
</main>`;
}
function page(nm,slug,cat,mi,via,rows,toAirport){
  const url=toAirport?`${slug}-to-gatwick-airport-taxi`:`gatwick-airport-to-${slug}-taxi`;
  const h1=toAirport?`${nm} to Gatwick Airport Taxi`:`Gatwick Airport to ${nm} Taxi`;
  const low=rows.length?rows[0].t:null;
  const title=`${h1} | ${low?'From &pound;'+low+' | ':''}Gatwick Airport Taxis`;
  const desc=`Pre-booked fixed-fare taxi ${toAirport?'from '+nm+' to Gatwick Airport':'from Gatwick Airport to '+nm}, about ${mi} miles by road.${low?' Fares from \u00a3'+low+'.':''} Meet and greet, flight tracking, cars for groups and luggage.`;
  let h=donor;
  h=h.replace(/<title>[\s\S]*?<\/title>/,`<title>${title}</title>`);
  h=h.replace(/<meta name="description" content="[\s\S]*?">/,`<meta name="description" content="${esc(desc)}">`);
  h=h.replace(/<link rel="canonical" href="[^"]*">/,`<link rel="canonical" href="https://gatwick-airporttaxis.com/${url}/">`);
  h=h.replace(/<main id="top">[\s\S]*?<\/main>/,buildMain(nm,slug,cat,mi,via,rows,toAirport));
  return {url,h};
}
let made=0,skipped=0,nofare=0;
const log=[];
for(const [id,[nm,slug,addr,cat,via]] of Object.entries(MAP)){
  const mi=milesOf(id); if(mi==null){nofare++;continue;}
  const rows=fares(addr,mi);
  for(const toAirport of [false,true]){
    const {url,h}=page(nm,slug,cat,mi,via,rows,toAirport);
    const dir=p.join(ROOT,url);
    if(fs.existsSync(p.join(dir,'index.html'))||fs.existsSync(dir+'.html')){skipped++;continue;}
    if(APPLY){fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(p.join(dir,'index.html'),h);}
    made++; if(log.length<6)log.push(url+'  '+mi+'mi  from £'+(rows[0]?rows[0].t:'-'));
  }
}
console.log('made',made,'skipped(existing)',skipped,'no-miles',nofare,APPLY?'APPLIED':'DRY');
log.forEach(l=>console.log('  ',l));
