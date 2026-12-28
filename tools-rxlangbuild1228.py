#!/usr/bin/env python3
"""rushxo: Arabic and Chinese district pages with hreflang. [--apply]"""
import os,re,sys,json,html,datetime
ROOT='/var/www/rushxo.co.uk'; APPLY='--apply' in sys.argv
L=json.load(open('/root/px/rxlang1228.json'))
BASE='https://rushxo.co.uk'
DN={'mayfair':'Mayfair','knightsbridge':'Knightsbridge','kensington':'Kensington','westminster':'Westminster',
 'victoria':'Victoria','paddington':'Paddington','bloomsbury':'Bloomsbury','covent-garden':'Covent Garden',
 'kings-cross':"King's Cross",'marble-arch':'Marble Arch','earls-court':"Earl's Court",'south-bank':'South Bank',
 'tower-hill':'Tower Hill','shoreditch':'Shoreditch','canary-wharf':'Canary Wharf'}
META={'ar':dict(code='ar',dir='rtl',name='العربية',site='رشكسو',
        back='الصفحة بالإنجليزية',
        desc='سيارة أجرة مُسبقة الحجز من مطارات لندن إلى %s بسعر ثابت يُتفق عليه عند الحجز.'),
      'zh':dict(code='zh-Hans',dir='ltr',name='中文',site='Rushxo',
        back='English version',
        desc='从伦敦各机场前往%s的预约专车，预订时即确定固定价格。'),
      'es':dict(code='es',dir='ltr',name='Español',site='Rushxo',
        back='Versión en inglés',
        desc='Traslado privado reservado desde los aeropuertos de Londres a %s, con tarifa fija acordada al reservar.'),
      'fr':dict(code='fr',dir='ltr',name='Français',site='Rushxo',
        back='Version anglaise',
        desc='Transfert privé réservé depuis les aéroports de Londres vers %s, avec un tarif fixe convenu à la réservation.')}
CSS=('<style>.lx{max-width:860px;margin:0 auto;padding:24px 16px;font-size:1.05rem;line-height:1.9}'
 '.lx h1{font-size:1.8rem;line-height:1.35;margin-bottom:14px}.lx h2{font-size:1.25rem;margin:26px 0 10px}'
 '.lx ul{margin:0 0 14px 22px}.lx li{margin-bottom:7px}'
 '.lxcta{display:inline-block;background:#f5b301;color:#1a1a1a;font-weight:700;padding:14px 28px;'
 'border-radius:10px;text-decoration:none;margin:18px 0;font-size:1.05rem}'
 '.lxbox{border:1px solid #d9dee8;border-radius:12px;padding:16px;margin:18px 0;background:#f7f9fc}'
 '.lxnav{font-size:.95rem;margin-bottom:18px}.lxnav a{margin-inline-end:14px}'
 '[dir=rtl] .lx{text-align:right}</style>')
def esc(t): return html.escape(str(t).strip(),quote=False)
def page(lang,slug,v):
    m=META[lang]; en=DN[slug]
    alt=[f'<link rel="alternate" hreflang="en-GB" href="{BASE}/heathrow-to-{slug}-hotels-taxi.html">',
         f'<link rel="alternate" hreflang="x-default" href="{BASE}/heathrow-to-{slug}-hotels-taxi.html">']
    for l2 in L:
        if slug in L[l2]:
            alt.append(f'<link rel="alternate" hreflang="{META[l2]["code"]}" href="{BASE}/{l2}/{slug}/">')
    tips=''.join(f'<li>{esc(x)}</li>' for x in v.get('tips',[]) if x)
    fq=v.get('faq',[])
    faq=(f'<h2>{esc(fq[0])}</h2><p>{esc(fq[1])}</p>' if len(fq)==2 else '')
    onav=''.join(f'<a href="/{l2}/{slug}/">{esc(META[l2]["name"])}</a>'
                 for l2 in L if l2!=lang and slug in L[l2] and l2 in META)
    return f'''<!DOCTYPE html>
<html lang="{m['code']}" dir="{m['dir']}">
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(v['h1'])} | Rushxo</title>
<meta name="description" content="{esc(m['desc'] % en)}">
<link rel="canonical" href="{BASE}/{lang}/{slug}/">
{''.join(alt)}
<meta property="og:title" content="{esc(v['h1'])}">
<meta property="og:url" content="{BASE}/{lang}/{slug}/">
{CSS}</head>
<body><div class="lx">
<p class="lxnav"><a href="/heathrow-to-{slug}-hotels-taxi.html">{esc(m['back'])}</a>{onav}</p>
<h1>{esc(v['h1'])}</h1>
<p>{esc(v.get('intro',''))}</p>
<a class="lxcta" href="/book.html">{esc(v.get('cta','Book'))}</a>
<h2>{esc(en)}</h2><p>{esc(v.get('about',''))}</p>
{'<ul>'+tips+'</ul>' if tips else ''}
{faq}
<div class="lxbox"><p><a href="/heathrow-to-{slug}-hotels-taxi.html">{esc(m['back'])}</a></p></div>
<a class="lxcta" href="/book.html">{esc(v.get('cta','Book'))}</a>
</div></body></html>'''
n=0; urls=[]
for lang in L:
    for slug,v in L[lang].items():
        d=os.path.join(ROOT,lang,slug)
        if APPLY:
            os.makedirs(d,exist_ok=True)
            open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(page(lang,slug,v))
        n+=1; urls.append(f'{BASE}/{lang}/{slug}/')
print('language pages',n)
if APPLY:
    sm=os.path.join(ROOT,'sitemap.xml')
    if os.path.exists(sm):
        x=open(sm,encoding='utf-8').read(); dt=datetime.date.today().isoformat()
        new=''.join(f'<url><loc>{u}</loc><lastmod>{dt}</lastmod><changefreq>monthly</changefreq></url>'
                    for u in urls if u not in x)
        if new and '</urlset>' in x:
            open(sm,'w',encoding='utf-8').write(x.replace('</urlset>',new+'</urlset>'))
        print('sitemap added',new.count('<url>'))
    else: print('no sitemap.xml')
print('APPLIED' if APPLY else 'DRY')
