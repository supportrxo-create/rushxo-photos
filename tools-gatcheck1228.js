const fs=require('fs');
const FARE=require('/docker/gatwick-airporttaxis/booking-data/fare-engine.js');
const d=JSON.parse(fs.readFileSync('/docker/getlondontransfer/html/rxfw-miles.json','utf8'));
const ids=d.ids,n=d.n,buf=Buffer.from(d.d,'base64');
const vals=[];for(let i=0;i+1<buf.length;i+=2)vals.push(buf.readUInt16LE(i));
const M={};let k=0;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){M[i+'_'+j]=M[j+'_'+i]=vals[k++];}
const mi=(a,b)=>{const i=ids.indexOf(a),j=ids.indexOf(b);return i<0||j<0?null:M[i+'_'+j]/10;};
const LGW='Gatwick Airport RH6 0NP';
// published figures scraped earlier from the live pages
const pub={ltn:{id:'ltn',addr:'Luton Airport LU2',saloon:85,mpv:95},
           lcy:{id:'lcy',addr:'London City Airport E16',saloon:75,mpv:85},
           cambridge:{id:'cambridge',addr:'Cambridge CB1',saloon:120,mpv:135}};
console.log('route            miles  pub_sal  eng_sal   pub_mpv  eng_mpv');
for(const kx in pub){const p=pub[kx],m=mi('lgw',p.id);
  const s=Math.round(FARE.price('Saloon',m,LGW,p.addr,false,null).total);
  const v=Math.round(FARE.price('MPV',m,LGW,p.addr,false,null).total);
  console.log(`lgw-${kx}`.padEnd(16),String(m).padEnd(6),String(p.saloon).padEnd(8),String(s).padEnd(9),String(p.mpv).padEnd(9),v);}
