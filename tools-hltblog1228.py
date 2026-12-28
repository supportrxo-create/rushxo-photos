#!/usr/bin/env python3
"""hltblog1228: original HLT blog posts on topics Heathrow's own blog covers (our words, facts checked 28 Dec 2026, links to official sources)"""
import os, re, sys, json
G = {'LIBONLY': True, '__name__': 'lib'}
try: exec(compile(open('/root/px/hlttools1228.py', encoding='utf-8').read(), 'hlttools1228', 'exec'), G)
except SystemExit: pass
APPLY = '--apply' in sys.argv
e, page, PAGES, faq_html, ROOT, MARK, BOOK = (G[k] for k in ('e', 'page', 'PAGES', 'faq_html', 'ROOT', 'MARK', 'BOOK'))
del PAGES[:]
CRB = [('Home', '/'), ('Blog', '/blog/')]
def post(slug, title, desc, h1, lead, secs, faqs, tools):
    body = '<h1>%s</h1><p class="lead">%s</p>' % (e(h1), e(lead))
    for h, ps in secs:
        body += '<h2>%s</h2>' % e(h) + ''.join(('<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in p)) if isinstance(p, list) else '<p>%s</p>' % p for p in ps)
    body += '<div class="box"><strong>Useful tools:</strong> ' + ' &middot; '.join('<a href="%s">%s</a>' % (u, e(t)) for u, t in tools) + '</div>'
    body += '<p class="noprint"><a class="btn" href="%s">Book your Heathrow transfer</a></p>' % e(BOOK) + faq_html(faqs)
    body += '<p class="small">Published 28 December 2026. Rules and services change, so check the official sources linked before you travel.</p>'
    page('blog/%s/index.html' % slug, title, desc, CRB + [(h1, '/blog/%s/' % slug)], body, faqs)
post('heathrow-special-assistance-guide', 'Heathrow Special Assistance: How to Book Help, Step by Step', 'How to arrange assistance at Heathrow: booking through your airline 48 hours ahead, help points, sunflower lanyards, step-free routes and getting to the terminal by car.',
 'Heathrow Special Assistance: A Step-by-Step Guide', 'If you or someone you travel with needs extra help, a little planning makes Heathrow far easier. Here is how assistance works, from home to the gate and back.',
 [('1. Book through your airline', ['Assistance at Heathrow is arranged through your airline, tour operator or travel agent. Ask when you book your ticket or at least 48 hours before you fly, and give details of your return flight too.']),
  ('2. Plan how you get to the terminal', ['Help points are in every official car park, designated drop-off point and bus, train and Underground station. Press the button and the assistance team will guide you or come to meet you.',
    'A pre-booked car takes you kerb to kerb to the Departures forecourt, so there are no stations or changes. Tell us about wheelchairs or walking aids when you book.']),
  ('3. Consider a sunflower lanyard', ['A sunflower lanyard tells Heathrow colleagues you may need extra time or support with a hidden disability. It does not book assistance by itself, so still arrange help with your airline.']),
  ('4. Allow extra time', ['If you are using assistance, Heathrow suggests allowing about three hours to get through the airport.']),
  ('5. On arrival', ['If you booked help, you are met at the aircraft. Accessible transport is available between terminals, and after Arrivals an Assistance bus runs from the terminal forecourts. Your driver can meet you in the Arrivals hall.'])],
 [('How far ahead should I book assistance at Heathrow?', 'At least 48 hours before you fly, through your airline, tour operator or travel agent. Many airlines let you add it when you book your ticket.'),
  ('What if I did not book assistance?', 'Use a help point in a car park, drop-off area or station, or ask in the terminal. Help is still available but may take longer.')],
 [('/tools/heathrow-step-free-access/', 'Step-free access planner'), ('/tools/when-to-leave-for-heathrow/', 'When to leave for Heathrow'), ('https://www.heathrow.com/at-the-airport/assistance-and-accessibility', 'Heathrow assistance (official)')])
post('self-connecting-at-heathrow', 'Self-Connecting at Heathrow: Separate Tickets, Terminals and Timing', 'Changing planes at Heathrow on separate tickets: collect your bags, change terminal by free train, check in again and clear security. How much time to allow.',
 'Self-Connecting at Heathrow: A Practical Guide', 'Booked two separate tickets through Heathrow? Your airline will not connect your bags or protect your onward flight, so you need to plan the gap yourself.',
 [('What self-connecting means', ['On one booking, bags are usually checked through and you stay airside, using the free connections bus between terminals. On separate tickets you go through passport control, collect your bags and check in again for your next flight.']),
  ('Getting between terminals', ['Free Heathrow Express and Elizabeth line trains run from Terminals 2 and 3 to Terminal 4 (about 30 minutes on average) and Terminal 5 (about 20 minutes). Collect a free transfer ticket from the station machines.']),
  ('Allow enough time', [['Time to leave the aircraft and pass passport control', 'Baggage reclaim if you have checked bags', 'The transfer to your next terminal', 'Your next airline\'s advice: Heathrow suggests arriving 2 hours before UK and European flights and 3 hours before long-haul']]),
  ('Flying on from another London airport?', ['Gatwick, Stansted, Luton and London City are all a road journey away. Our connection planner works out whether your gap is long enough and shows the fixed fare.'])],
 [('Do I need to collect my bags when self-connecting at Heathrow?', 'Yes, on separate tickets you normally collect your bags and check them in again for your next flight.'),
  ('Is the train between Heathrow terminals free?', 'Yes. Heathrow Express and Elizabeth line trains between Terminals 2 and 3 and Terminals 4 and 5 are free with an inter-terminal transfer ticket from the station machines.')],
 [('/tools/heathrow-connection-planner/', 'Connection planner'), ('/tools/heathrow-check-in-times/', 'Check-in times'), ('https://www.heathrow.com/connecting-flights', 'Heathrow connecting flights (official)')])
post('heathrow-2-litre-liquids-rule', 'Heathrow 2 Litre Liquids Rule Explained: What Changed at Security', 'Heathrow now lets you carry liquids in containers up to 2 litres and keep laptops in your bag at security. What it means, the exceptions, and your return flight.',
 'Heathrow\'s 2 Litre Liquids Rule Explained', 'New scanners at every Heathrow terminal changed what you can carry through security. Here is what is different, and what has not changed.',
 [('What changed', ['At Terminals 2, 3, 4 and 5 you can carry liquids, gels and aerosols in containers of up to 2 litres each, and they stay in your cabin bag during screening. Laptops and tablets stay in your bag too.']),
  ('What has not changed', [['Reusable metal or insulated bottles must be empty at security', 'Up to two pieces of hand baggage, each no larger than 56 x 45 x 25cm', 'Power banks and spare batteries go in the cabin, never the hold', 'Banned items such as fireworks, flammable liquids and lighter fluid are still banned']]),
  ('Watch your return flight', ['The rule applies to flights leaving Heathrow. The airport you fly home from sets its own limits, and many still allow only 100ml containers.'])],
 [('Do I still need a clear plastic bag at Heathrow?', 'No. Liquids in containers up to 2 litres can stay in your cabin bag at all four terminals.'),
  ('Does the 2 litre rule apply on my flight back?', 'Only if the airport you fly from allows it. Check before you pack for the return journey.')],
 [('/tools/heathrow-hand-luggage-rules/', 'Hand luggage rules and banned items'), ('/tools/heathrow-airline-baggage-allowance/', 'Airline baggage allowance'), ('https://www.heathrow.com/at-the-airport/security-and-baggage/hand-baggage-and-liquids', 'Heathrow hand baggage (official)')])
for rel, url, html in PAGES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p) and MARK not in open(p, encoding='utf-8', errors='replace').read(): print('EXISTS-NOT-OURS', rel); continue
    print(('WRITE ' if APPLY else 'DRY ') + url)
    if APPLY: os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(html)
bi = os.path.join(ROOT, 'blog/index.html'); M8 = '<!--hltblog1228-->'
if APPLY and os.path.exists(bi):
    s = open(bi, encoding='utf-8', errors='replace').read()
    box = M8 + '<section style="max-width:1100px;margin:24px auto;padding:0 20px"><h2>New Heathrow guides</h2><ul>' + ''.join('<li><a href="%s">%s</a></li>' % (u.replace('https://heathrowlicensedtaxis.co.uk', ''), re.search(r'<h1>(.*?)</h1>', h).group(1)) for r, u, h in PAGES) + '</ul></section>'
    s = re.sub(re.escape(M8) + r'<section.*?</section>', lambda m: box, s, flags=re.S) if M8 in s else s.replace('</main>', box + '</main>', 1)
    open(bi, 'w', encoding='utf-8').write(s)
    smi = os.path.join(ROOT, 'sitemap-tools1228.xml'); old = open(smi).read(); have = set(re.findall(r'<loc>([^<]+)</loc>', old)) | {u for r, u, h in PAGES}
    open(smi, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join('<url><loc>%s</loc></url>' % u for u in sorted(have)))
print('hltblog1228', 'APPLIED' if APPLY else 'DRY', len(PAGES))
