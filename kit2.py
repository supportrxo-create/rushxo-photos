import re,os,sys,html,shutil,glob
H=os.path.dirname(os.path.abspath(__file__)); go='--apply' in sys.argv
only=[a[7:] for a in sys.argv if a.startswith('--only=')]
RX='/var/www/rushxo.co.uk/'; TG='/var/www/taxionthego.co.uk/'; BK=H+'/backup2/'
E=lambda t: html.escape(t,quote=True)
M2='<!--enrich2-20261224-->'; ML='<!--rxl-->'
P=set(os.path.basename(p)[:-4] for p in glob.glob(RX+'photos/*.jpg') if not re.search('image_|vito|st-james-park|hampden|download',p))
AIR=('heathrow','gatwick','luton','stansted','london-city-airport','southend-airport','birmingham-airport','manchester-airport','norwich-airport')
NEAR={'the-savoy':'covent-garden','covent-garden-hotels':'covent-garden','the-ritz-london':'piccadilly','claridges':'mayfair','the-connaught':'mayfair','the-dorchester':'mayfair','the-berkeley':'knightsbridge','corinthia-london':'westminster','rosewood-london':'holborn','bloomsbury-hotels':'holborn','the-ned':'city-of-london','the-landmark-london':'marylebone','hilton-london-metropole':'paddington','shangri-la-the-shard':'london-bridge','canary-wharf-hotels':'canary-wharf','earls-court-hotels':'kensington'}
NICE={'o2-arena':'The O2','bst-hyde-park':'Hyde Park','excel-london':'ExCeL London','lords-cricket-ground':"Lord's Cricket Ground",'kings-cross-station':"King's Cross Station",'st-pancras':'St Pancras','st-pancras-station':'St Pancras Station','tottenham-hotspur-stadium':'Tottenham Hotspur Stadium','the-oval':'The Oval','southampton-cruise':'Southampton cruise port','warner-bros-studio-tour':'Warner Bros. Studio Tour'}
def nice(k): return NICE.get(k) or ' '.join(w if w in('and','on','upon','of') else w.capitalize() for w in k.split('-'))
def side(x):
  x=re.sub(r'-(taxis?|transfers?|cab|minibus|chauffeur)(-.*)?$','',x); return re.sub(r'-[a-z]{1,2}\d{1,2}[a-z]?$','',x)
def photo(x):
  if x in NEAR: return NEAR[x]
  if x in('southampton-cruise-port','southampton-cruise-terminal','southampton-cruise'): return 'southampton-cruise'
  if x=='city': return 'london-city-airport'
  for c in (x,x+'-station',re.sub('-airport$','',x),re.sub('-station$','',x)):
    if c in P: return c
def copy():
  k=None;o={}
  for l in open(H+'/copy2.txt',encoding='utf-8').read().splitlines():
    if l.startswith('#'): k,n=l[1:].split('|'); o[k]={'n':n}
    elif l.strip(): a=l.split('|'); o[k][a[0]]=a[1:]
  return o
C=copy(); used=set(); n=dict(copy=0,photo=0,tool=0,files=0); noanchor=[]
def big(p):
  return p if not os.path.exists(RX+'photos/w/'+p+'.webp') else p
def do(root,rel):
  p=root+rel; s=o=open(p,encoding='utf-8',errors='surrogateescape').read()
  if re.search(r'booking|admin|portal|privacy|terms|cookie|contact|widget|checkout|login|pay|thank|corporate-api|404|google',rel): return
  if '<h1' not in s or '</body>' not in s or re.search(r'<meta[^>]*noindex',s,re.I) or re.search(r'http-equiv=.refresh',s,re.I): return
  lang=re.search(r'<html[^>]*lang=["\']?([a-z]+)',s,re.I)
  if lang and lang[1].lower()!='en': return
  slug=rel[:-5]
  if slug.endswith('/index'): slug=slug[:-6]
  slug=slug.split('/')[-1]; anchor=re.search(r'<section[^>]*>\s*<p>\s*<a class="btn" href="/rushxo-booking\.html"',s)
  k=slug[:-10] if slug.endswith('-transfers') else None
  if root==RX and k in C and M2 not in s:
    c=C[k]; cr='-southampton-cruise' in k
    t=('Planning your %s arrival day','Luggage and packing for your %s cruise') if cr else ('Getting to and from %s by road','Where to meet your driver at %s')
    x=M2+'<section style="max-width:1080px;margin:2rem auto;padding:0 1rem"><h2>%s</h2><p>%s</p><h2>%s</h2><p>%s</p><h2>A common question</h2><h3>%s</h3><p>%s</p></section>'%(E(t[0]%c['n']),E(c['R'][0]),E(t[1]%c['n']),E(c['S'][0]),E(c['Q'][0]),E(c['Q'][1]))
    if anchor: i=anchor.start()
    else:
      h=re.search(r'(?s)<h2[^>]*>(?:(?!</h2>).)*common questions',s); i=s.rfind('<section',0,h.start()) if h else -1
      if i<0: i=s.find('</main>')
    if i>0: s=s[:i]+x+s[i:]; n['copy']+=1; used.add(k)
    else: noanchor.append(k)
  if ML not in s:
    a,b=(slug.split('-to-',1)+[''])[:2] if '-to-' in slug else (slug,'')
    a,b=side(a),side(b); pa,pb=photo(a),photo(b) if b else None
    pic=pa if pa and pa not in AIR else (pb if pb and pb not in AIR else pa or pb)
    f=''
    if pic and '<img' not in s[s.find('<h1'):]:
      f='<figure class="rxl-f"><img src="/photos/w/%s.webp" width="960" height="540" loading="lazy" decoding="async" alt="%s"><figcaption>Illustrative image: %s</figcaption></figure>'%(pic,E('Car at '+nice(pic)),E(nice(pic))); n['photo']+=1
    q='' if re.search(r'fare-widget\.js',s) else ' data-p="%s" data-q="%s"'%(E(nice(a)) if (b or pa) and a!='city' else '',E(nice(b)) if b and b!='city' else ('London City Airport' if b=='city' else ''))
    w='<div class="rxl"%s></div>'%q if q else ''
    if w: n['tool']+=1
    an=re.search(r'<section[^>]*>\s*<h2>Journeys from',s); i=an.start() if an else -1
    if i<0:
      i=s.find('</main>')
      if i<0:
        fs=[m.start() for m in re.finditer('<footer',s)]; i=fs[-1] if fs else s.rfind('</body>')
    s=s[:i]+ML+f+w+s[i:]
    j=s.rfind('</body>'); s=s[:j]+'<script src="/assets/rx-live.js?v=2" defer></script>'+s[j:]
  if s!=o:
    n['files']+=1
    if go:
      d=BK+p.lstrip('/'); os.makedirs(os.path.dirname(d),exist_ok=True)
      if not os.path.exists(d): shutil.copy2(p,d)
      open(p,'w',encoding='utf-8',errors='surrogateescape').write(s)
for root in (RX,TG):
  before=dict(n)
  for d,ds,fs in os.walk(root):
    ds[:]=[x for x in ds if not re.search(r'bak|backup|staging|corporate|^\.|archive|old|phpmailer|vendor|logs|data',x)]
    for f in fs:
      if not f.endswith('.html'): continue
      rel=os.path.relpath(os.path.join(d,f),root)
      if only and rel not in only: continue
      do(root,rel)
  print(root,{k:n[k]-before[k] for k in n})
print('copy not placed:',sorted(set(C)-used)); print('APPLIED' if go else 'DRY RUN')
