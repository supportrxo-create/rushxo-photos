/* Bring stale Gatwick route-page fares up to the approved tariff. [--apply] */
const fs=require('fs'),p=require('path');
const APPLY=process.argv.includes('--apply');
const FARE=require('/docker/gatwick-airporttaxis/booking-data/fare-engine.js');
const d=JSON.parse(fs.readFileSync('/docker/getlondontransfer/html/rxfw-miles.json','utf8'));
const ids=d.ids,n=d.n,buf=Buffer.from(d.d,'base64');
const vals=[];for(let i=0;i+1<buf.length;i+=2)vals.push(buf.readUInt16LE(i));
const M={};let k=0;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){M[i+'_'+j]=M[j+'_'+i]=vals[k++];}
const mi=id=>{const i=ids.indexOf('lgw'),j=ids.indexOf(id);return i<0||j<0?null:M[i+'_'+j]/10;};
const LGW='Gatwick Airport RH6 0NP';
// page dir -> [miles id, destination address]
const T={'gatwick-to-cambridge':['cambridge','Cambridge CB1'],
         'gatwick-to-luton':['ltn','Luton Airport LU2'],
         'gatwick-to-london-city':['lcy','London City Airport E16'],
         'gatwick-to-canterbury':['canterbury','Canterbury CT1']};
// row label -> engine vehicle class
const V=[[/^saloon/i,'Saloon'],[/^estate/i,'Saloon'],[/^executive/i,'Executive'],
         [/people carrier|^mpv/i,'MPV'],[/minibus|9 ?seat/i,'9 Seater']];
const ROOT='/docker/gatwick-airporttaxis/site';
let changed=0;
for(const [dir,[id,addr]] of Object.entries(T)){
  const f=p.join(ROOT,dir,'index.html');
  if(!fs.existsSync(f)){console.log('MISSING',dir);continue;}
  const m=mi(id); if(m==null){console.log('NO MILES',dir);continue;}
  let h=fs.readFileSync(f,'utf8');const before=h;
  const rep=[];
  h=h.replace(/<tr>[\s\S]*?<\/tr>/g,row=>{
    const first=(row.match(/<t[dh][^>]*>\s*([^<]{1,40}?)\s*<\/t[dh]>/)||[])[1]||'';
    const hit=V.find(([rx])=>rx.test(first.trim())); if(!hit)return row;
    let t=null; try{t=Math.round(FARE.price(hit[1],m,LGW,addr,false,null).total);}catch(e){return row;}
    let done=false;
    const out=row.replace(/(&pound;|\u00a3)\s*(\d+)/g,(mm,sym,old)=>{
      if(done)return mm; done=true;
      if(String(old)!==String(t))rep.push(`${first.trim()}: ${old} -> ${t}`);
      return sym+t;});
    return out;});
  if(h!==before){changed++;console.log(dir,`(${m}mi)`);rep.forEach(r=>console.log('   ',r));
    if(APPLY)fs.writeFileSync(f,h);}
}
console.log('pages changed',changed,APPLY?'APPLIED':'DRY');
