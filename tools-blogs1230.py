#!/usr/bin/env python3
"""Publish new original guides/blog posts on the three sites with the weakest
counts: airporttaxihire.com (+3 guides), taxionthego.co.uk (+3 guides),
gatwick-airporttaxis.com (+3 blog posts). Articles come from articles1230.json
(DeepSeek-drafted, fact-audited). Each site: clone an existing post's shell,
swap title/meta/canonical/og, rebuild <main>, reuse the site's own phone
(pulled from the template), link the hub, extend the sitemap. Idempotent.
Created paths logged to /root/px/blogs1230.jsonl"""
import os, re, json, sys, datetime

APPLY = '--apply' in sys.argv
ARTS = json.load(open('/root/px/articles1230.json'))

SITES = {
 'ath': dict(root='/docker/airporttaxihire/site', base='https://airporttaxihire.com',
             section='guides', tpl='guides/airport-transfer-booking-checklist/index.html',
             brand='Airport Taxi Hire', book='/booking/'),
 'totg': dict(root='/var/www/taxionthego.co.uk', base='https://taxionthego.co.uk',
              section='guides', tpl='guides/o2-arena-taxi-greenwich-woolwich-bexley/index.html',
              brand='Taxi On The Go', book='/'),
 'gat': dict(root='/docker/gatwick-airporttaxis/site', base='https://gatwick-airporttaxis.com',
             section='blog', tpl='blog/gatwick-airport-taxi-tips/index.html',
             brand='Gatwick Airport Taxis', book='/booking/'),
}

log = open('/root/px/blogs1230.jsonl', 'a') if APPLY else None
today = datetime.date.today()
datestr = today.strftime('%d %B %Y').lstrip('0')

for key, cfg in SITES.items():
    root, base, sec = cfg['root'], cfg['base'], cfg['section']
    tplp = os.path.join(root, cfg['tpl'])
    if not os.path.isfile(tplp):
        print(key, 'TEMPLATE MISSING', tplp); continue
    tpl = open(tplp, encoding='utf-8').read()
    i, j = tpl.find('<main'), tpl.find('</main>')
    if i < 0 or j < 0:
        print(key, 'no <main> in template'); continue
    head, tail = tpl[:i], tpl[j + len('</main>'):]
    m = re.search(r'tel:\+44\d+', tpl)
    tel = m.group(0) if m else ''
    teldisp = ('0' + tel[7:]) if tel else ''
    wrap_open = '<main id="top"><div class="nb29">' if 'nb29' in tpl[i:j] else \
                '<main id="top"><div style="max-width:860px;margin:0 auto;padding:26px 20px">'
    cta = '<p><strong>Need a fixed-price car?</strong> <a href="' + cfg['book'] + '">Get your quote</a>'
    if tel:
        cta += ' or call <a href="' + tel + '">' + teldisp + '</a>'
    cta += '.</p>'

    made = []
    for slug, a in ARTS.get(key, {}).items():
        out = os.path.join(root, sec, slug, 'index.html')
        if os.path.exists(out):
            print(key, 'exists, skip:', slug); continue
        url = f'{base}/{sec}/{slug}/'
        h = head
        h = re.sub(r'<title>.*?</title>', '<title>' + a['title'] + '</title>', h, 1, re.S)
        h = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\g<1>' + a['desc'] + r'\g<2>', h, 1)
        h = re.sub(r'(rel="canonical" href=")[^"]*(")', r'\g<1>' + url + r'\g<2>', h, 1)
        h = re.sub(r'(href=")[^"]*(" rel="canonical")', r'\g<1>' + url + r'\g<2>', h, 1)
        h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', r'\g<1>' + a['title'] + r'\g<2>', h, 1)
        h = re.sub(r'(<meta property="og:description" content=")[^"]*(")', r'\g<1>' + a['desc'] + r'\g<2>', h, 1)
        h = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r'\g<1>' + url + r'\g<2>', h, 1)
        h = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
        crumb = ('<p class="cr"><a href="/">Home</a> / <a href="/' + sec + '/">' +
                 ('Guides' if sec == 'guides' else 'Blog') + '</a></p>')
        main = (wrap_open + crumb + '<h1>' + a['h1'] + '</h1>'
                '<p class="mt">Published ' + datestr + ' by ' + cfg['brand'] + '</p>'
                + a['body'] + cta + '</div></main>')
        page = h + main + tail
        made.append(slug)
        print(('WROTE ' if APPLY else 'DRY ') + out, len(page), 'bytes')
        if APPLY:
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, 'w', encoding='utf-8').write(page)
            log.write(json.dumps({'created': out}) + '\n')

    # hub links
    hubp = os.path.join(root, sec, 'index.html')
    if os.path.isfile(hubp) and made:
        hub = open(hubp, encoding='utf-8').read()
        links = ''.join('<li><a href="/' + sec + '/' + s + '/">' + ARTS[key][s]['h1'] + '</a></li>'
                        for s in made if '/' + sec + '/' + s + '/' not in hub)
        if links:
            km = re.search(r'<li>\s*<a href="/' + sec + '/[a-z0-9-]+/"', hub)
            if km:
                le = hub.find('</li>', km.start())
                hub2 = hub[:le + 5] + links + hub[le + 5:]
            else:
                le = hub.find('</main>')
                ins = '<ul class="newg1230">' + links + '</ul>'
                hub2 = (hub[:le] + ins + hub[le:]) if le > 0 else hub
            if hub2 != hub:
                print(key, 'hub: adding', links.count('<li>'), 'links')
                if APPLY:
                    open(hubp, 'w', encoding='utf-8').write(hub2)

    # sitemap
    smp = os.path.join(root, 'sitemap.xml')
    if os.path.isfile(smp) and made:
        sm = open(smp, encoding='utf-8').read()
        add = ''.join(f'<url><loc>{base}/{sec}/{s}/</loc><lastmod>{today.isoformat()}</lastmod></url>'
                      for s in made if f'/{sec}/{s}/' not in sm)
        if add and '</urlset>' in sm:
            print(key, 'sitemap: adding entries')
            if APPLY:
                open(smp, 'w', encoding='utf-8').write(sm.replace('</urlset>', add + '</urlset>'))

print('APPLIED' if APPLY else 'DRY RUN')
