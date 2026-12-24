import os,random,subprocess
B=os.path.dirname(os.path.abspath(__file__))+'/backup2'; bad=[];L=[]
for d,_,fs in os.walk(B+'/var/www'):
  for f in fs:
    b=os.path.join(d,f); p=b[len(B):]; a=open(b,errors='surrogateescape').read(); s=open(p,errors='surrogateescape').read(); L.append(p)
    same=lambda t: s.count(t)==a.count(t)
    bal=s.count('<section')-s.count('</section>')==a.count('<section')-a.count('</section>')
    if len(s)<=len(a) or not same('<body') or not same('</body>') or not same('<h1') or not bal or s.count('rx-live.js')!=1: bad.append(p)
print('changed',len(L),'bad',len(bad),bad[:5])
random.seed(4); c=[]
for p in random.sample(L,min(60,len(L))):
  u='https://'+p[9:].replace('index.html','')+'?v=9'
  r=subprocess.run(['curl','-sL','-w','%{http_code}',u],capture_output=True,text=True,errors='ignore').stdout
  if not r.endswith('200') or 'rx-live.js?v=2' not in r: c.append((u,r[-3:]))
print('live sample 60, failures:',c)
