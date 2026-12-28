// Compute real Gatwick fares from the approved engine + cached road miles.
const fs=require('fs'),path='/docker/gatwick-airporttaxis/booking-data/fare-engine.js';
const FARE=require(path);
const d=JSON.parse(fs.readFileSync('/docker/getlondontransfer/html/rxfw-miles.json','utf8'));
const ids=d.ids,n=d.n,buf=Buffer.from(d.d,'base64');
const vals=[];for(let i=0;i+1<buf.length;i+=2)vals.push(buf.readUInt16LE(i));
const M={};let k=0;
for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){M[i+'_'+j]=M[j+'_'+i]=vals[k++];}
const miles=(a,b)=>{const i=ids.indexOf(a),j=ids.indexOf(b);return i<0||j<0?null:M[i+'_'+j]/10;};
const VEH=['Saloon','MPV','Executive','9 Seater'];
const LGW='Gatwick Airport RH6 0NP';
function quote(destAddr,id){
  const mi=miles('lgw',id); if(mi==null)return null;
  const o={miles:mi};
  for(const v of VEH){
    try{const r=FARE.price(v,mi,LGW,destAddr,false,null);o[v]=Math.round(r.total);}catch(e){o[v]='ERR:'+e.message;}
  }
  return o;
}
console.log('engine version',FARE.version);
for(const [id,addr] of [['lhr','Heathrow Airport TW6'],['vic','Victoria Station SW1V'],['brighton','Brighton BN1'],['ocean','Ocean Terminal Southampton SO14'],['o2','The O2 Greenwich SE10']]){
  console.log(id,JSON.stringify(quote(addr,id)));
}
