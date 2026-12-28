const fs=require('fs');
const FARE=require('/docker/gatwick-airporttaxis/booking-data/fare-engine.js');
const d=JSON.parse(fs.readFileSync('/docker/getlondontransfer/html/rxfw-miles.json','utf8'));
const ids=d.ids,n=d.n,buf=Buffer.from(d.d,'base64');
const vals=[];for(let i=0;i+1<buf.length;i+=2)vals.push(buf.readUInt16LE(i));
const M={};let k=0;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){M[i+'_'+j]=M[j+'_'+i]=vals[k++];}
const mi=(a,b)=>{const i=ids.indexOf(a),j=ids.indexOf(b);return i<0||j<0?null:M[i+'_'+j]/10;};
console.log('--- basePrice vs price(wood) for LGW runs ---');
const LGW='Gatwick Airport RH6 0NP';
for(const [id,addr] of [['ltn','Luton Airport LU2'],['lcy','London City Airport E16'],['cambridge','Cambridge CB1'],['lhr','Heathrow Airport TW6']]){
  const m=mi('lgw',id);
  const b=FARE.basePrice('Saloon',m,LGW,addr,false,null);
  const w=FARE.price('Saloon',m,LGW,addr,false,null);
  console.log(id.padEnd(11),'mi',String(m).padEnd(6),'base',Math.round(b.total),'wood',Math.round(w.total));
  if(b.lines)console.log('     lines:',JSON.stringify(b.lines).slice(0,300));
}
