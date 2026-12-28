#!/usr/bin/env python3
"""hltpdf1228 (runs in the workspace): printable PDFs for heathrowlicensedtaxis.co.uk/tools -> hltpdf/*.pdf
Inputs: the two CSV downloads from /tools/data/, hlttools1228.json, hlttools2.json."""
import csv, json, os, sys, collections
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
FD = '/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('DV', FD + 'DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('DVB', FD + 'DejaVuSans-Bold.ttf'))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('DV', normal='DV', bold='DVB', italic='DV', boldItalic='DVB')
NAVY = colors.HexColor('#0b1b33'); GREY = colors.HexColor('#5b6573'); LINE = colors.HexColor('#d5dae1'); BLUE = colors.HexColor('#1a73e8')
SITE = 'https://heathrowlicensedtaxis.co.uk'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hltpdf'); os.makedirs(OUT, exist_ok=True)
DL = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/Downloads'
H1 = ParagraphStyle('h1', fontName='DVB', fontSize=19, leading=23, textColor=NAVY, spaceAfter=4)
H2 = ParagraphStyle('h2', fontName='DVB', fontSize=12.5, leading=16, textColor=NAVY, spaceBefore=9, spaceAfter=4)
P = ParagraphStyle('p', fontName='DV', fontSize=9.6, leading=13.2, textColor=colors.HexColor('#1d2430'))
SM = ParagraphStyle('sm', parent=P, fontSize=8.2, leading=11, textColor=GREY)
TICK = ParagraphStyle('t', parent=P, fontSize=10, leading=14)
TD = ParagraphStyle('td', parent=P, fontSize=8.4, leading=10.5)
def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def frame(title, tool_url):
    def on(c, d):
        c.saveState(); w, h = d.pagesize
        c.setFillColor(NAVY); c.rect(0, h - 15 * mm, w, 15 * mm, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont('DVB', 11); c.drawString(14 * mm, h - 9.5 * mm, 'Heathrow Licensed Taxis')
        c.setFont('DV', 8.5); c.drawRightString(w - 14 * mm, h - 9.5 * mm, 'heathrowlicensedtaxis.co.uk')
        c.setFillColor(GREY); c.setFont('DV', 7.6)
        c.drawString(14 * mm, 10.5 * mm, 'Pre-booked private hire  ·  Fixed fare agreed when you book  ·  Flight tracking  ·  Meet and greet')
        c.drawRightString(w - 14 * mm, 10.5 * mm, 'page %d' % d.page)
        c.setFillColor(BLUE); c.drawString(14 * mm, 6.5 * mm, 'Online version and booking: ' + tool_url.replace('https://', ''))
        c.linkURL(tool_url, (14 * mm, 5 * mm, w - 40 * mm, 9.5 * mm), relative=0)
        c.restoreState()
    return on
def build(fn, title, tool_url, story, land=False):
    ps = landscape(A4) if land else A4
    doc = SimpleDocTemplate(os.path.join(OUT, fn), pagesize=ps, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=22 * mm, bottomMargin=18 * mm,
                            title=title, author='Heathrow Licensed Taxis', subject=title, creator='heathrowlicensedtaxis.co.uk')
    f = frame(title, tool_url); doc.build(story, onFirstPage=f, onLaterPages=f)
    print('pdf', fn, os.path.getsize(os.path.join(OUT, fn)))
def link(url, text=None): return '<a href="%s" color="#1a73e8">%s</a>' % (url, esc(text or url.replace('https://', '')))
def ticks(items):
    t = Table([[Paragraph('☐', ParagraphStyle('b', parent=TICK, fontSize=13)), Paragraph(esc(i), TICK)] for i in items], colWidths=[8 * mm, None])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LINEBELOW', (0, 0), (-1, -1), 0.4, LINE), ('BOTTOMPADDING', (0, 0), (-1, -1), 4), ('TOPPADDING', (0, 0), (-1, -1), 3)]))
    return t
def blanks(labels):
    t = Table([[Paragraph(esc(l), P), ''] for l in labels], colWidths=[70 * mm, 70 * mm], rowHeights=[9 * mm] * len(labels))
    t.setStyle(TableStyle([('LINEBELOW', (1, 0), (1, -1), 0.6, GREY), ('VALIGN', (0, 0), (-1, -1), 'BOTTOM')])); return t
C1 = json.load(open('hlttools1228.json', encoding='utf-8')); C2 = json.load(open('hlttools2.json', encoding='utf-8'))
# ---- 1/2 departure + arrivals tick sheets
for key, fn, url in (('departure_checklist', 'heathrow-departure-checklist.pdf', SITE + '/tools/heathrow-departure-checklist/'),
                     ('arrivals_checklist', 'heathrow-arrivals-checklist.pdf', SITE + '/tools/heathrow-arrivals-checklist/')):
    d = C1[key]; ttl = d['h1'].split(':')[0].strip(); st = [Paragraph(esc(ttl), H1), Paragraph('Flight: ____________   Terminal: ______   Date: ____________   Pickup time: ________', P), Spacer(1, 4)]
    for s in d['sections']: st += [KeepTogether([Paragraph(esc(s['title']), H2), ticks(s['items'])])]
    st += [Spacer(1, 8), Paragraph('Check your terminal, airline deadlines and any Heathrow charges with your airline or the official Heathrow site. Book online: %s' % link(SITE + '/booking/'), SM)]
    build(fn, ttl, url, st)
# ---- 3. terminal tick sheets T2-T5
t = C2['terminal']
for n in (2, 3, 4, 5):
    st = [Paragraph('Heathrow Terminal %d Taxi Tick Sheet' % n, H1), Paragraph('Flight: ____________   Date: ____________   Pickup or drop-off time: ________   Meeting point: ____________', P), Spacer(1, 4)]
    for s in t['sections']: st += [KeepTogether([Paragraph(esc(s['title'].replace('Terminal 2', 'Terminal %d' % n)), H2), ticks([i.replace('Terminal 2', 'Terminal %d' % n) for i in s['items']])])]
    st += [Spacer(1, 8), Paragraph('Terminal %d taxi guide: %s   ·   Check your terminal with your airline or the official Heathrow site; terminals can change.' % (n, link(SITE + '/heathrow-terminal-%d-taxi/' % n)), SM)]
    build('heathrow-terminal-%d-tick-sheet.pdf' % n, 'Heathrow Terminal %d Taxi Tick Sheet' % n, SITE + '/tools/heathrow-terminal-tick-sheets/#t%d' % n, st)
# ---- 4. pickup / drop-off worksheet
st = [Paragraph('Heathrow Pickup &amp; Drop-off Time Worksheet', H1), Paragraph('Work out the time to book. Every minute here is your own planning allowance: your airline\'s advice comes first.', P),
      Paragraph('Arrivals: what time to book your pickup', H2),
      blanks(['Scheduled landing time', '+ Landing to leaving the aircraft', '+ Passport control', '+ Baggage reclaim (if hold luggage)', '+ Walk to the meeting point', '+ Extra buffer', '= Pickup time to book']),
      Paragraph('Give us your flight number: with flight tracking the driver follows your actual landing time. Calculator: %s' % link(SITE + '/tools/heathrow-pickup-time-calculator/'), SM),
      Paragraph('Departures: what time to be picked up', H2),
      blanks(['Flight departure time', '− Time to be at the terminal before take-off', '= Be at the terminal by', '− Journey time to Heathrow', '− Traffic buffer', '= Pickup time to book']),
      Paragraph('Calculator: %s' % link(SITE + '/tools/when-to-leave-for-heathrow/'), SM)]
build('heathrow-pickup-and-drop-off-worksheet.pdf', 'Heathrow Pickup and Drop-off Time Worksheet', SITE + '/tools/heathrow-pickup-time-calculator/', st)
# ---- 5. fare price list
rows = list(csv.reader(open(os.path.join(DL, 'hlt1228_heathrow-taxi-fares.csv'), encoding='utf-8')))
hdr, data = rows[0], rows[1:]
grp = collections.defaultdict(list)
for r in data: grp[r[1]].append(r)
order = (['London'] if 'London' in grp else []) + sorted(g for g in grp if g != 'London')
short = ['Saloon', 'MPV', 'Executive', 'V-Class', 'Minibus']
st = [Paragraph('Heathrow Taxi Fares: Price List', H1),
      Paragraph('One-way fixed fares from, for journeys to and from Heathrow at standard times, as shown on our route pages (December 2026). '
                'Your exact fixed fare is confirmed in the booking form before you pay. Fare calculator: %s' % link(SITE + '/tools/heathrow-taxi-cost-calculator.html'), P), Spacer(1, 4)]
for g in order:
    tb = [[g, 'Miles'] + short]
    for r in grp[g]: tb.append([Paragraph(link(r[8], r[0]), TD), r[2]] + [('£' + x) if x else '–' for x in r[3:8]])
    T = Table(tb, colWidths=[78 * mm, 18 * mm] + [30 * mm] * 5, repeatRows=1)
    T.setStyle(TableStyle([('FONT', (0, 0), (-1, -1), 'DV', 8.4), ('FONT', (0, 0), (-1, 0), 'DVB', 8.4), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#eef2f7')), ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
                           ('LINEBELOW', (0, 0), (-1, -1), 0.3, LINE), ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    st += [Spacer(1, 5), T]
build('heathrow-taxi-fares-price-list.pdf', 'Heathrow Taxi Fares: Price List', SITE + '/tools/heathrow-taxi-cost-calculator.html', st, land=True)
# ---- 6. nearest airport table
rows = list(csv.reader(open(os.path.join(DL, 'hlt1228_nearest-airport-to-london-venues.csv'), encoding='utf-8')))
hdr, data = rows[0], rows[1:]
AIRS = ['Heathrow', 'Gatwick', 'Stansted', 'Luton', 'London City', 'Southend']
tb = [[Paragraph('<b>Venue or attraction</b>', TD), Paragraph('<b>Area</b>', TD), Paragraph('<b>Closest</b>', TD)] + [Paragraph('<b>%s</b>' % a, TD) for a in AIRS]]
for r in data:
    tb.append([Paragraph(esc(r[0]), TD), Paragraph(esc(r[1]), TD), Paragraph('<b>%s</b>' % esc(r[2]), TD)] + ['%s mi · %s min' % (r[3 + i], r[9 + i]) for i in range(6)])
T = Table(tb, colWidths=[52 * mm, 38 * mm, 24 * mm] + [27.5 * mm] * 6, repeatRows=1)
T.setStyle(TableStyle([('FONT', (0, 0), (-1, -1), 'DV', 7.6), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#eef2f7')), ('BACKGROUND', (3, 1), (3, -1), colors.HexColor('#f6f8fb')),
                       ('LINEBELOW', (0, 0), (-1, -1), 0.3, LINE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
st = [Paragraph('Closest Airport to London Venues &amp; Attractions', H1),
      Paragraph('Road miles and typical drive time without traffic from each London airport, from OpenStreetMap routing (© OpenStreetMap contributors). '
                'Allow more time at busy times and on event days. Interactive version: %s' % link(SITE + '/tools/nearest-airport-to-london-attractions/'), P), Spacer(1, 5), T]
build('closest-airport-to-london-venues.pdf', 'Closest Airport to London Venues and Attractions', SITE + '/tools/nearest-airport-to-london-attractions/', st, land=True)
# ---- 7. hand luggage rules + packing list
K = json.load(open('hltpack1228.json', encoding='utf-8')); LB = {'yes': 'Yes', 'no': 'No', 'check': 'Check first'}
COL = {'yes': '#137333', 'no': '#b3261e', 'check': '#a15c00'}
st = [Paragraph('Heathrow Hand Luggage Rules &amp; Packing List', H1),
      Paragraph('At Heathrow Terminals 2, 3, 4 and 5: liquids in containers up to 2 litres each stay in your bag; laptops stay in your bag; up to two pieces of hand baggage '
                '(each up to 56 x 45 x 25cm). Power banks, spare batteries and vapes go in the cabin, never the hold. Your return flight follows the rules of the airport you fly back from. '
                'Checked %s against Heathrow, GOV.UK and CAA guidance. Rules can change: check with your airline before you fly.' % esc(K['checked']), P)]
for k, c in enumerate(K['cats']):
    tb = [['Item', 'Hand', 'Hold', 'Good to know']]
    for i in K['items']:
        if i[1] != k: continue
        tb.append([Paragraph(esc(i[0]), TD), Paragraph('<font color="%s"><b>%s</b></font>' % (COL[i[2]], LB[i[2]]), TD), Paragraph('<font color="%s"><b>%s</b></font>' % (COL[i[3]], LB[i[3]]), TD), Paragraph(esc(i[4]), TD)])
    T = Table(tb, colWidths=[58 * mm, 19 * mm, 19 * mm, 86 * mm], repeatRows=1)
    T.setStyle(TableStyle([('FONT', (0, 0), (-1, 0), 'DVB', 8.4), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#eef2f7')), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                           ('LINEBELOW', (0, 0), (-1, -1), 0.3, LINE), ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    st += [Paragraph(esc(c), H2), T]
st += [Paragraph('What to take: packing tick sheet', H1)]
for t, xs in K['pack']: st += [KeepTogether([Paragraph(esc(t), H2), ticks(xs)])]
st += [Spacer(1, 6), Paragraph('Sources: ' + ' · '.join(link(u, n) for n, u in K['sources']), SM)]
build('heathrow-hand-luggage-rules-and-packing-list.pdf', 'Heathrow Hand Luggage Rules and Packing List', SITE + '/tools/heathrow-hand-luggage-rules/', st)
