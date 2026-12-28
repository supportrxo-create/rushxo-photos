/* Harvest stated road miles + published fares from pre-existing Gatwick route
   pages, and compare each published Saloon fare with the approved tariff. */
const fs=require('fs'),p=require('path');
const FARE=require('/docker/gatwick-airporttaxis/booking-data/fare-engine.js');
const ROOT='/docker/gatwick-airporttaxis/site';
const LGW='Gatwick Airport RH6 0NP';
const MI=/about\s+([\d.]+)\s*miles/i;
const out={}; const cmp=[];
for(const d of fs.readdirSync(ROOT)){
  const f=p.join(ROOT,d,'index.html');
  if(!fs.existsSync(f))continue;
  let to=null,town=null;
  let m=d.match(/^(.+)-to-gatwick-airport-taxi$/); if(m){town=m[1];to=true;}
  m=d.match(/^gatwick-airport-to-(.+)-taxi$/); if(m){town=m[1];to=false;}
  if(!town)continue;
  const s=fs.readFileSync(f,'utf8');
  if(s.includes('class="groute"'))continue;      // skip pages built today
  const mm=s.match(MI); if(!mm)continue;
  const mi=parseFloat(mm[1]); if(!isFinite(mi))continue;
  out[town]=mi;
  // first published £ figure on the page
  const pm=s.match(/(?:&pound;|\u00a3)\s*(\d{2,4})/);
  if(pm){
    const pub=parseInt(pm[1],10);
    let eng=null; try{eng=Math.round(FARE.price('Saloon',mi,LGW,town.replace(/-/g,' ')+', UK',false,null).total);}catch(e){}
    if(eng)cmp.push({town,mi,pub,eng,ratio:+(pub/eng).toFixed(2)});
  }
}
fs.writeFileSync('/root/px/gattownmiles.json',JSON.stringify(out));
console.log('towns with real stated miles:',Object.keys(out).length);
console.log('published-vs-tariff comparisons:',cmp.length);
const under=cmp.filter(c=>c.ratio<0.8), ok=cmp.filter(c=>c.ratio>=0.8&&c.ratio<=1.25);
console.log('  within 25% of tariff:',ok.length,'   under by >20%:',under.length);
console.log('sample under-priced:');
under.sort((a,b)=>a.ratio-b.ratio).slice(0,8).forEach(c=>
  console.log(`   ${c.town.padEnd(26)} ${String(c.mi).padEnd(6)}mi  published £${String(c.pub).padEnd(4)} tariff £${c.eng}`));
console.log('sample in-line:');
ok.slice(0,5).forEach(c=>console.log(`   ${c.town.padEnd(26)} ${String(c.mi).padEnd(6)}mi  published £${String(c.pub).padEnd(4)} tariff £${c.eng}`));
