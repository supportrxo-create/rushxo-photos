import re,json,shutil,time,sys
H='/docker/getlondontransfer/html/';P='\u00a3'
bk='/root/px/glt1226/before-'+time.strftime('%H%M%S')+'-'
def faq_html(qs,cls,head=''):
  return '<section class="'+cls+'">\n'+(('<h2>'+head+'</h2>\n') if head else '')+''.join('<div class="faq-item"><h3>'+q+'</h3><p>'+a+'</p></div>\n' for q,a in qs)+'</section>\n'
def strip(s): return re.sub(r'<[^>]+>','',s).replace('&amp;','&')
def add_ld(t,qs):
  done=[0]
  def f(m):
    d=json.loads(m.group(2));tg=d
    if isinstance(d,dict) and '@graph' in d: tg=[x for x in d['@graph'] if x.get('@type')=='FAQPage'][0]
    if isinstance(tg,dict) and tg.get('@type')=='FAQPage':
      have={q['name'] for q in tg['mainEntity']}
      for q,a in qs:
        if strip(q) not in have: tg['mainEntity'].append({'@type':'Question','name':strip(q),'acceptedAnswer':{'@type':'Answer','text':strip(a)}})
      done[0]=1
    return m.group(1)+json.dumps(d,ensure_ascii=False)+m.group(3)
  t=re.sub(r'(<script[^>]*application/ld\+json[^>]*>)((?:(?!</script>).)*?"FAQPage"(?:(?!</script>).)*?)(</script>)',f,t,count=1,flags=re.S)
  return t,done[0]
def meta(t,title,desc):
  t=re.sub(r'<title>.*?</title>','<title>'+title+'</title>',t,count=1,flags=re.S)
  t=re.sub(r'<meta name="description"[^>]*>\s*','',t)
  t=t.replace('</title>','</title>\n<meta name="description" content="'+desc+'">',1)
  for k in ('og:title','twitter:title'): t=re.sub(r'(<meta[^>]+(?:property|name)="'+k+'"[^>]+content=")[^"]*',lambda m:m.group(1)+title,t)
  for k in ('og:description','twitter:description'): t=re.sub(r'(<meta[^>]+(?:property|name)="'+k+'"[^>]+content=")[^"]*',lambda m:m.group(1)+desc,t)
  return t
def before_h2(t,h,block):
  i=t.find('>'+h)
  if i<0: raise SystemExit('heading not found: '+h)
  j=t.rfind('<h2',0,i)
  s=t.rfind('<section',0,j);s=s if s!=-1 and t.find('</section>',s)>j else j
  return t[:s]+block+t[s:]

A='best-london-taxi-app.html'
QA=[('What is the best alternative to Uber for pre-booked Heathrow and Gatwick transfers?','A licensed pre-booked private hire operator. With Get London Transfer you get a fixed fare agreed before you travel, with no surge pricing, plus flight tracking, 60 minutes of free waiting and meet and greet in Arrivals. You book online, with no app to download. See our <a href="/heathrow-airport-transfers.html">Heathrow</a> and <a href="/gatwick-airport-transfers.html">Gatwick</a> transfer pages for fares.'),
('Do taxi apps run early enough to get to the airport for a 5am flight?','They can, but an app only looks for a driver when you request the ride, and there are usually fewer drivers about in the early hours. For a very early flight, booking a fixed-fare airport transfer in advance means your car and fare are arranged before you go to bed.'),
('What is the best option for a family of five or an XL group ride in London?','App XL cars vary in boot space. If you have five or more passengers with suitcases, pre-book a <a href="/mpv-hire-london.html">6-seater MPV</a> or an <a href="/8-seater-minicab-london.html">8-seater minibus</a> so the seats and luggage space are guaranteed at one fixed price.'),
('Which taxi option is best for business travellers in London?','For regular company travel, a <a href="/corporate.html">corporate account</a> gives you weekly invoicing and one point of contact, instead of collecting individual app receipts.')]
AS=('<aside class="app-vs-prebooked-cta" aria-label="Pre-booked fixed-fare alternative to taxi apps">\n<h2>When pre-booking beats any taxi app</h2>\n'
 '<p>Apps are fine for short hops in central London. For airport runs, early starts and groups, a pre-booked fixed fare is usually the safer choice, and you can book online without downloading an app:</p>\n<ul>\n'
 '<li><strong>Airport transfers at a fixed price:</strong> <a href="/heathrow-airport-transfers.html">Heathrow</a>, <a href="/gatwick-airport-transfers.html">Gatwick</a>, <a href="/stansted-airport-transfers.html">Stansted</a> and <a href="/luton-airport-transfers.html">Luton</a>, with flight tracking and 60 minutes of free waiting. London to Heathrow starts from '+P+'136.</li>\n'
 '<li><strong>Room for groups and luggage:</strong> a <a href="/mpv-hire-london.html">6-seater MPV</a> or <a href="/8-seater-minicab-london.html">8-seater minibus</a> at one upfront fare.</li>\n'
 '<li><strong>Business travel:</strong> a <a href="/corporate.html">corporate account</a> with weekly invoicing.</li>\n</ul>\n'
 '<p><a href="/" class="gb-btn gb-btn--book">Get a fixed-fare quote, no app needed &rarr;</a></p>\n</aside>\n')
B='blog/heathrow-express-vs-elizabeth-line-vs-piccadilly.html'
QB=[('Is it cheaper to park at Heathrow or take a taxi?','It depends on how long you are away and where you start. Heathrow parking is charged by the day, so the cost grows with every day of your trip, plus fuel and the shuttle bus from long-stay car parks. A pre-booked taxi is a fixed fare for each journey, whatever the length of your trip: London to Heathrow starts from '+P+'136 each way. For a long trip, or for a family that would otherwise need two cars, the taxi can work out cheaper. Get a quote and compare it with the parking price for your dates.')]
PK=('<section class="heathrow-parking-vs-taxi">\n<h2>Heathrow parking vs a fixed-fare taxi</h2>\n'
 '<p>If you are thinking of driving instead of taking the train, compare the full cost. Heathrow parking is charged by the day, so a two-week trip costs far more than a weekend. Add fuel, the shuttle bus from long-stay parking, and the London ULEZ charge if your car does not meet the standard.</p>\n'
 '<p>A pre-booked <a href="/heathrow-airport-transfers.html">Heathrow transfer</a> is a fixed fare per journey, however long you are away. London to Heathrow starts from '+P+'136 each way, with flight tracking and 60 minutes of free waiting on your return. Families can book one <a href="/mpv-hire-london.html">6-seater MPV</a> or <a href="/8-seater-minicab-london.html">8-seater minibus</a> instead of taking two cars.</p>\n'
 '<p><a href="/heathrow-airport-transfers.html" class="gb-btn gb-btn--book">Compare your Heathrow fare &rarr;</a></p>\n</section>\n')
JOBS=[(A,'Best London Taxi App 2026: Uber vs Bolt vs FreeNow &amp; Alternatives',
 'Uber, Bolt, FreeNow and Gett compared for London on price, surge and airport runs, plus when a pre-booked fixed fare with no app beats them for early flights, groups and business.',
 AS+faq_html(QA,'faq-section app-alt-faq','Uber alternatives and pre-booking: common questions'),'How we compared them',QA,'app-vs-prebooked-cta'),
 (B,'Heathrow Express vs Piccadilly Line vs Elizabeth Line (2026): Cost &amp; Time',
 'Heathrow Express vs Piccadilly line vs Elizabeth line compared on fares, journey time and luggage, plus how parking and a fixed-fare taxi from '+P+'136 stack up.',
 PK+faq_html(QB,'faq-section parking-faq'),'Practical tips before you board',QB,'heathrow-parking-vs-taxi')]
ap='--apply' in sys.argv
for f,ti,de,blk,h2,qs,mark in JOBS:
  t=open(H+f,encoding='utf-8').read();o=t
  t=meta(t,ti,de)
  if mark not in t: t=before_h2(t,h2,blk)
  t,ok=add_ld(t,qs)
  print(f,len(o),'->',len(t),'| faq schema','ok' if ok else 'NOT FOUND')
  if ap: shutil.copy(H+f,bk+f.replace('/','_'));open(H+f,'w',encoding='utf-8').write(t)
print('applied' if ap else 'dry run')
