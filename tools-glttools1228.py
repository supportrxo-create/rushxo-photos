#!/usr/bin/env python3
"""Two GLT travel tools: group fare splitter and MPV luggage fit. Usage: [--apply]"""
import os,re,sys
ROOT='/docker/getlondontransfer/html'; APPLY='--apply' in sys.argv
BOOK='/getlondontransfer-booking/'
CSS=('<style>.tlw{max-width:860px;margin:0 auto;padding:0 16px}.tlw h2{margin:26px 0 10px;font-size:1.35rem}'
 '.tlw p,.tlw li{line-height:1.7}.tlw ul{margin:0 0 12px 20px}'
 '.tlf{background:var(--panel,#111B30);border:1px solid var(--line,#22304D);border-radius:12px;padding:18px;margin:16px 0}'
 '.tlr{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}'
 '.tlf label{display:block;font-size:.9rem;color:var(--muted,#A2AFC7);margin-bottom:5px}'
 '.tlf input,.tlf select{width:100%;padding:11px;border-radius:9px;border:1px solid var(--line,#22304D);'
 'background:var(--panel-2,#0E1626);color:var(--text,#E9EDF5);font-size:1rem}'
 '.tlout{margin-top:16px;padding:16px;border-radius:10px;background:var(--panel-2,#0E1626);'
 'border:1px solid var(--line,#22304D);font-size:1.02rem;line-height:1.75}'
 '.tlbig{font-size:1.5rem;font-weight:800;color:var(--amber,#F5B942);display:block;margin-bottom:6px}'
 '.tlcta{display:inline-block;background:var(--amber,#F5B942);color:#111;font-weight:700;padding:12px 22px;'
 'border-radius:10px;text-decoration:none;margin:12px 0}'
 '@media(max-width:600px){.tlr{grid-template-columns:1fr}}</style>')
SPLIT=('<main class="hub-wrap">'+CSS+'<div class="tlw">'
 '<h1>Group Fare Splitter: What an MPV Costs Each Person</h1>'
 '<p>One MPV takes up to 6 passengers. Put in the MPV fare for your route and the number travelling, '
 'and this works out the cost per person, then compares it with everyone paying separately. '
 'Enter the fare from your own quote or route page. No fares are guessed here.</p>'
 '<div class="tlf"><div class="tlr">'
 '<div><label for="gf">MPV fare for the journey (&pound;)</label><input id="gf" type="number" min="0" step="1" value="120"></div>'
 '<div><label for="gp">People travelling</label><input id="gp" type="number" min="1" max="8" step="1" value="4"></div>'
 '<div><label for="ga">Cost per person the other way (&pound;)</label><input id="ga" type="number" min="0" step="0.5" value="25"></div>'
 '<div><label for="gr">Journey</label><select id="gr"><option value="1">One way</option><option value="2">Return</option></select></div>'
 '</div><div class="tlout" id="go" role="status" aria-live="polite"></div></div>'
 f'<a class="tlcta" href="{BOOK}">Get your MPV fare</a>'
 '<h2>Why a group often travels cheaper together</h2><ul>'
 '<li>The MPV fare covers the vehicle, not each seat, so the cost per person falls as the group grows.</li>'
 '<li>Everyone arrives together, which matters when one booking reference covers the whole party.</li>'
 '<li>Luggage travels with you instead of being split between vehicles.</li>'
 '<li>The fare is agreed when you book, so it does not change during the journey.</li></ul>'
 '<h2>Questions</h2>'
 '<h3>How many people fit in an MPV?</h3><p>Up to 6 passengers with 4 large cases. For 7, choose a V Class.</p>'
 '<h3>Does the fare change if we are fewer than 6?</h3><p>The MPV fare is for the vehicle, so it is the same whether 3 or 6 travel.</p>'
 '<h3>Where do I find the fare for my route?</h3><p>Each route page shows the MPV rate, or you can get a fare on the booking form.</p>'
 '<p><a href="/east-london-mpv/">East London MPV airport transfers</a> &middot; '
 '<a href="/tools/mpv-luggage-fit/">MPV luggage fit</a></p>'
 '<script>(function(){var f=document.getElementById("gf"),p=document.getElementById("gp"),'
 'a=document.getElementById("ga"),r=document.getElementById("gr"),o=document.getElementById("go");'
 'function n(e,d){var v=parseFloat(e.value);return isNaN(v)?d:v}'
 'function go(){var F=n(f,0),P=Math.max(1,Math.round(n(p,1))),A=n(a,0),R=parseInt(r.value,10)||1;'
 'var tot=F*R,per=tot/P,alt=A*P*R,d=alt-tot;'
 'var s="<span class=\\"tlbig\\">\\u00a3"+per.toFixed(2)+" each</span>";'
 's+="MPV total "+(R===2?"return ":"")+"\\u00a3"+tot.toFixed(2)+" split between "+P+(P===1?" person":" people")+".";'
 'if(A>0){s+="<br>Paying separately: \\u00a3"+alt.toFixed(2)+" for the group.";'
 's+="<br><b>"+(d>0?"The MPV saves \\u00a3"+d.toFixed(2)+" overall.":d<0?"Paying separately is \\u00a3"+Math.abs(d).toFixed(2)+" less overall.":"The two come out the same.")+"</b>"}'
 'if(P>6){s+="<br>More than 6 passengers needs a V Class or a second vehicle."}'
 'o.innerHTML=s}'
 '[f,p,a,r].forEach(function(e){e.addEventListener("input",go);e.addEventListener("change",go)});go()})();</script>'
 '</div></main>')
FIT=('<main class="hub-wrap">'+CSS+'<div class="tlw">'
 '<h1>MPV Luggage Fit: Will Your Bags Go In?</h1>'
 '<p>Tell us who is travelling and what you are carrying, and this suggests the vehicle that fits. '
 'It uses the capacities we publish: a saloon takes up to 4 passengers and 2 large cases, '
 'an MPV up to 6 and 4, and a V Class up to 7 and 5.</p>'
 '<div class="tlf"><div class="tlr">'
 '<div><label for="lp">Passengers</label><input id="lp" type="number" min="1" max="10" step="1" value="4"></div>'
 '<div><label for="ll">Large suitcases</label><input id="ll" type="number" min="0" max="12" step="1" value="3"></div>'
 '<div><label for="lc">Cabin bags</label><input id="lc" type="number" min="0" max="12" step="1" value="2"></div>'
 '<div><label for="lx">Pushchair, golf clubs or skis</label><select id="lx">'
 '<option value="0">None</option><option value="1">One item</option><option value="2">Two or more</option></select></div>'
 '</div><div class="tlout" id="lo" role="status" aria-live="polite"></div></div>'
 f'<a class="tlcta" href="{BOOK}">Book the right vehicle</a>'
 '<h2>What counts as a large case</h2><ul>'
 '<li>A large case is a full-size checked suitcase. Two cabin bags take up roughly the space of one large case.</li>'
 '<li>A folded pushchair, a golf bag or a ski bag each take about the space of one large case.</li>'
 '<li>Child seats take a passenger seat, so count a child in a seat as a passenger.</li>'
 '<li>Tell us about anything unusual when booking so the right vehicle is sent.</li></ul>'
 '<h2>Questions</h2>'
 '<h3>What if we are between sizes?</h3><p>Choose the larger vehicle. A boot that will not close delays everyone.</p>'
 '<h3>Can we put a case on a seat?</h3><p>Plan on luggage travelling in the boot, and book for the space you need.</p>'
 '<h3>More than 7 passengers?</h3><p>That needs a second vehicle. Both can be booked together.</p>'
 '<p><a href="/east-london-mpv/">East London MPV airport transfers</a> &middot; '
 '<a href="/tools/group-fare-splitter/">Group fare splitter</a></p>'
 '<script>(function(){var p=document.getElementById("lp"),l=document.getElementById("ll"),'
 'c=document.getElementById("lc"),x=document.getElementById("lx"),o=document.getElementById("lo");'
 'function n(e,d){var v=parseInt(e.value,10);return isNaN(v)?d:v}'
 'function go(){var P=Math.max(1,n(p,1)),L=n(l,0),C=n(c,0),X=parseInt(x.value,10)||0;'
 'var units=L+Math.ceil(C/2)+X,v,note="";'
 'if(P<=4&&units<=2){v="Saloon"}else if(P<=6&&units<=4){v="MPV"}else if(P<=7&&units<=5){v="V Class"}'
 'else{v="Two vehicles";note="Your party or luggage goes beyond one vehicle, so book two."}'
 'var s="<span class=\\"tlbig\\">"+v+"</span>";'
 's+=P+(P===1?" passenger":" passengers")+", luggage equal to about "+units+(units===1?" large case":" large cases")+".";'
 'if(note){s+="<br>"+note}else if(v==="Saloon"&&(P>3||units>1)){s+="<br>An MPV gives more room if you would rather not pack tight."}'
 'o.innerHTML=s}'
 '[p,l,c,x].forEach(function(e){e.addEventListener("input",go);e.addEventListener("change",go)});go()})();</script>'
 '</div></main>')
TOOLS=[('group-fare-splitter',SPLIT,'Group Fare Splitter: MPV Cost Per Person | Get London Transfer',
        'Work out what an MPV airport transfer costs each person and compare it with everyone paying separately.'),
       ('mpv-luggage-fit',FIT,'MPV Luggage Fit: Will Your Bags Go In? | Get London Transfer',
        'Check whether your passengers and luggage fit a saloon, MPV or V Class before you book an airport transfer.')]
donor=open(os.path.join(ROOT,'cities','newham','index.html'),encoding='utf-8',errors='replace').read()
n=0
for slug,main,title,desc in TOOLS:
    i=donor.find('<main'); j=donor.find('</main>')
    s=donor[:i]+main+donor[j+7:]
    url=f'https://getlondontransfer.co.uk/tools/{slug}/'
    s=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',s,count=1,flags=re.S)
    s=re.sub(r'(<meta name="description" content=")[^"]*(")',lambda m:m.group(1)+desc+m.group(2),s,count=1)
    s=re.sub(r'(<link rel="canonical" href=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),s,count=1)
    s=re.sub(r'(<meta property="og:url" content=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),s,count=1)
    s=re.sub(r'<script type="application/ld\+json">.*?</script>','',s,flags=re.S)
    d=os.path.join(ROOT,'tools',slug)
    if APPLY:
        os.makedirs(d,exist_ok=True); open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(s)
    n+=1; print(' ',slug,len(s))
print('tools',n,'APPLIED' if APPLY else 'DRY')
