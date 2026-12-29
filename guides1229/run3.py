"""Batch three: improve five guides each on Get London Transfer and Heathrow Licensed Taxis. No new pages."""
import sys,os,re,tarfile,time
import gen
rd=lambda f:open(f,encoding='utf-8').read()
S={'glt':dict(root='/docker/getlondontransfer/html/',acc='#d4a017',ink='inherit',btn='#111827',soft='rgba(127,127,127,.12)',rad='8px',w='860px'),
'hlt':dict(root='/docker/heathrowlicensedtaxis/html/',acc='#5b8def',ink='inherit',btn='#0b1a3a',soft='rgba(127,127,127,.12)',rad='8px',w='1000px')}
GA='<aside class="gb-cta"'
I=[
('glt','blog/cruise-transfer-southampton-guide.html',GA,[('Arrive 3 hours ahead.','Your cruise line gives you an arrival slot, so plan around that and not a fixed number of hours.')],'''
## Which terminal and which dock gate?
Southampton has five cruise terminals in two separate parts of the docks. Going to the wrong side costs time, so put the terminal name on your booking.
|Terminal|Part of the docks|Usual way in
|Ocean|Eastern Docks|Dock Gate 4
|QEII|Eastern Docks|Dock Gate 4, then further along
|City|Western Docks|Dock Gate 8 or 10
|Horizon|Western Docks|Dock Gate 10
|Mayflower|Western Docks|Dock Gate 10 or 20
Ships can be moved to another terminal. Check again with your cruise line a day or two before you sail.
## Work back from your boarding slot
- Find the arrival time on your boarding pass. Aim to be there no more than 15 to 30 minutes before it.
- Add the drive from London, usually around two hours, and more on summer weekends.
- Add at least 45 minutes for the M25, the M3 and queues near the docks.
Flying in for a cruise? Landing the day before is much safer than landing on the same morning.
## Before you leave home
- Tie on the luggage labels from your cruise line.
- Keep passports, medicines and valuables in your hand luggage. Your cases go to the ship separately.
- Give us the ship's name as well as the terminal.
## Coming home
You will be given a time to leave the ship. Book your pickup for at least 30 minutes after that, so you can collect your cases and clear customs.
'''),
('glt','blog/business-travel-london-chauffeur.html',GA,[],'''
## When a car is the right choice, and when it is not
|Your day|Our honest advice
|One meeting near a Tube or Elizabeth line station|Take the train
|Three or more stops with short gaps|Keep one car for the day
|Confidential calls between meetings|A car
|Heathrow to Canary Wharf in the evening rush|The Elizabeth line is often quicker
|Clients arriving together with luggage|A car or people carrier that meets them
## What to put on the booking
- The passenger's name and mobile, not only the booker's
- The company entrance or reception, because large offices often have several
- A cost code or purchase order number for the invoice
- How long each stop should take
## Make expenses painless
Ask for the receipt or invoice when you book, not a week later. Write the reason for the journey next to the cost code. One fixed price is easier to approve than a range, and there is nothing to explain if traffic was bad.
## For whoever does the booking
Send all changes in one message and ask for confirmation. If you book for several people, keep a short list of preferences, such as temperature, quiet or conversation, and luggage.
'''),
('glt','blog/gatwick-mpv-luggage-guide.html',GA,[],'''
## Match your group to a vehicle
|Your group|Typical luggage|Start with
|Couple|Two large cases|Saloon
|Two adults, two children|Three or four large cases|MPV
|Two adults, two children, pushchair|Three large cases|MPV
|Six adults|Six large cases|8-seat minibus
|Eight adults|One large case each|Ask about two vehicles
The more seats you use, the less space is left for cases. Seven people and six large cases will not normally fit in one MPV.
## Measure the awkward things
Pushchairs, travel cots, golf bags and skis cause more problems than suitcases. Send us their folded size. A photo of everything together in the hall is even better.
## Child seats use space too
A child seat takes a full seat, and a wide one can make the seat beside it too narrow for an adult. Tell us each child's age and height when you book.
## Which Gatwick terminal?
Check whether you need North or South before you travel, and put it on your booking. If you go to the wrong one, a free shuttle train links them in about two minutes.
'''),
('glt','blog/heathrow-pickup-guide.html',GA,[('Shared central arrivals area. Follow Meeting Point signs.','These are separate buildings, and each has its own arrivals hall. Follow the Meeting Point signs in the terminal where you land.')],'''
## From the plane to the car
- Switch your phone on and check for a message from your driver.
- Go through passport control, then collect your bags.
- Walk through customs into the arrivals hall.
- Look for the board with your name, or go to the meeting point and wait there.
Stay inside the building. Drivers cannot wait on the forecourt outside.
## If you cannot see your driver
|What you see|What to do
|Lots of boards, none with your name|Check the name you gave when you booked
|You are in a different terminal|Message us with the terminal. Do not start walking
|No signal|Join the airport Wi-Fi and use WhatsApp
|Your bags are missing|Tell us before you queue at the airline desk
## Messages you can copy
"Landed, waiting for bags at Terminal 3." "Through customs, standing by the meeting point." Short messages like these are all your driver needs.
## Stay safe
Do not go with anyone who offers you a taxi inside the terminal. Your driver will know your name and destination, so ask them to tell you.
'''),
('glt','blog/london-chauffeur-etiquette.html',GA,[],'''
## Small questions people worry about
|Question|Answer
|Should I open the door myself?|Either is fine. Wait a moment if the driver is walking round
|Can I take phone calls?|Yes. Use headphones if others are in the car
|Can we change the music or temperature?|Yes, just ask
|May I bring a pet?|Tell us when you book, so we send the right car
|Can we make an extra stop?|Often, but ask first. It may change the price
|Do I shake hands?|If you like. A simple hello is enough
## If you are booking for a guest
Tell the driver how the guest likes to be addressed, and whether they prefer quiet. Give your own number as well, so that small problems come to you and not to them.
## If something is not right
Say so during the journey. Most things, such as the route, the heating or the driving style, can be put right at once. If you would rather not say it in the car, message us and we will deal with it.
'''),
('hlt','blog/heathrow-2-litre-liquids-rule/index.html','<h2>Questions</h2>',[],'''
## Exceptions that catch people out
|Item|What to know
|Flights to Australia|Liquids in containers over 100ml cannot go on these flights
|Metal or insulated bottle|Empty it first, then refill it after security
|Breast milk|Allowed in clear containers of up to 2 litres, even without your baby. It must be liquid, not frozen
|Several large bottles|The limit is for each container, but your airline's bag size and weight limits still apply
## Changing planes on the way
The rule covers security at Heathrow. If you go through security again at another airport, that airport's rule applies. A large bottle that was fine here could be taken away there. Put it in your hold bag if you are not sure.
## Why it matters for your timing
Not unpacking liquids and laptops makes security simpler, but queues still happen. Keep to your airline's advice on when to arrive, and use our [leave-for-Heathrow tool](/tools/when-to-leave-for-heathrow/) to plan the drive.
'''),
('hlt','blog/heathrow-terminals-explained/index.html','<h2>Planning your taxi time</h2>',[],'''
## Which trains serve which terminal
|Station|Elizabeth line|Heathrow Express|Piccadilly line
|Terminals 2 and 3|Yes|Yes|Yes
|Terminal 4|Yes|Change at Terminals 2 and 3|Yes
|Terminal 5|Yes|Yes|Yes
After Terminals 2 and 3 the railway splits. A train goes to Terminal 4 or Terminal 5, never both, so check the front of the train.
## What to do if you go to the wrong terminal
- **Between 2 and 3:** walk. It takes about ten minutes.
- **To 4 or 5 from the centre:** take the free train. Allow about 30 minutes for Terminal 4 and 20 for Terminal 5.
- **Between 4 and 5:** go back to Terminals 2 and 3 and change trains. Allow at least an hour.
You need a free inter-terminal ticket from the station machines. Trains do not run all night, so ask staff about buses in the early hours.
## Check these before you book a car
The terminal is on your e-ticket, in the airline's app and on the Heathrow website. For a return trip, check both directions, because you may not land at the terminal you left from. Our [pickup time calculator](/tools/heathrow-pickup-time-calculator/) can help with the way home.
'''),
('hlt','blog/self-connecting-at-heathrow/index.html','<h2>Questions</h2>',[],'''
## Add up a realistic gap
|Stage|Quick day|Slow day
|Off the aircraft and walk in|15 minutes|30 minutes
|Passport control|15 minutes|60 minutes
|Collect bags|20 minutes|45 minutes
|Change terminal|0 to 30 minutes|45 minutes
|Check-in time your next airline asks for|2 hours|3 hours
|**Total**|**About 3 to 3½ hours**|**About 6 hours**
These are our planning figures, not Heathrow's. If a missed flight would be expensive, plan for the slow day or stay overnight.
## Do you need permission to enter the UK?
Collecting your bags means passing through the UK border. Many visitors need an ETA or a visa for this, even for a few hours. Check on [GOV.UK](https://www.gov.uk/eta) before you buy separate tickets.
## If your first flight is late
The second airline can treat you as a no-show. Contact it before the flight closes, as some will move you for a fee. Ask your travel insurer about cover for missed connections on separate tickets, because many policies leave it out.
## Make it easier
- Travel with hand luggage only, if you can.
- Choose two flights from the same terminal.
- Take the earliest first flight of the day.
'''),
('hlt','blog/heathrow-special-assistance-guide/index.html','<h2>Questions</h2>',[],'''
## The codes your airline may use
|Code|What it means
|WCHR|You can manage steps, but need a wheelchair for long distances
|WCHS|You cannot manage steps, but can walk to your seat
|WCHC|You need help all the way to your seat
|BLND|You are blind or have low vision
|DEAF|You are deaf or hard of hearing
Check that the right code is on your booking. The wrong one can send the wrong help.
## What to tell your taxi company
The airport cannot see your taxi booking, and we cannot see your assistance booking. Please tell us:
- whether you will stay in your wheelchair or move to a car seat
- the type, size and weight of the chair, and whether it folds
- whether you want help from your front door
- if a carer or assistance dog is coming
## On the way home
Assisted passengers are often the last to leave the aircraft. Tell us you have assistance, so that the driver expects it. Ask the airport team to bring you to the meeting point in arrivals, not only to baggage reclaim.
## If your plans change
A new flight needs a new assistance request. Check with the airline that it has been carried across, then send us the new flight number.
'''),
('hlt','blog/private-hire-or-black-cab-at-heathrow/index.html','SECTION:Sources</h2>',[],'''
## Side by side
|Question|Black cab|Pre-booked private hire
|Do I need to book?|No. Join the rank|Yes, always
|How is the price set?|By the meter|Agreed when you book
|What if traffic is bad?|The meter keeps running|The agreed price normally stays the same
|Will someone meet me?|No|Yes, if you ask for it
|Can I choose the vehicle?|You take the next cab|Yes, by size
|Is it wheelchair accessible?|Yes|Ask when you book
|What if my flight is late?|It makes no difference|Give your flight number, so the pickup moves too
## Questions to ask before you book private hire
- Who licenses you, and what is your operator licence number?
- Does the price include airport parking and waiting time?
- What happens if my flight is cancelled?
- When will I get the driver's name and registration?
## The one to avoid
Anyone who comes up to you in the terminal offering a lift is not a legal choice, whatever badge they show. Black cabs wait at the rank. Private hire drivers only collect people who have booked.
'''),
]
EX='<style>.nb29.nb29i{max-width:none;margin:0;padding:6px 0 14px;font-size:inherit;color:inherit}.nb29.nb29s{color:inherit;padding:10px 20px 24px}.nb29i td,.nb29i th,.nb29s td,.nb29s th{color:inherit!important}.nb29.nb29i td,.nb29.nb29s td{background:transparent}.nb29 td,.nb29 th{border-bottom-color:rgba(127,127,127,.35)}.nb29.nb29i a:not(.go),.nb29.nb29s a:not(.go){color:inherit}</style>'
if __name__=='__main__':
    GO='--apply' in sys.argv;W={};bad=0
    for k,f,an,subs,body in I:
        c=S[k];p=c['root']+f;s=rd(p)
        if '<!--nb29more-->' in s: print('already',f);continue
        b=gen.md(body)
        for h in set(re.findall(r'href="(/[^"#]*)',b)):
            r=c['root']+h.strip('/')
            if not any(os.path.isfile(x) for x in(r,r+'/index.html',r+'.html')): print('MISSING',f,h);bad+=1
        for a,z in subs:
            if s.count(a)<1: print('TEXT NOT FOUND',f,a);bad+=1
            s=s.replace(a,z)
        n=len(re.findall(r'<c2\b',s));s=re.sub(r'<(/?)c2\b',r'<\1h2',s)
        cls='nb29i'
        if an.startswith('SECTION:'):
            m=s.index(an[8:]);i=s.rindex('<section',0,m);cls='nb29s'
        else:
            assert s.count(an)==1,(f,an,s.count(an));i=s.index(an)
            t='<!-- contact-box:start -->'
            if s[:i].rstrip().endswith(t): i=s.rindex(t,0,i)
        W[p]=s[:i]+'<!--nb29more-->'+gen.css(c)+EX+'<div class="nb29 '+cls+'">'+b+'</div>'+s[i:]
        print('ok',k,f[5:50],'headings fixed',n,'corrections',len(subs))
    print('files',len(W),'problems',bad)
    if GO and not bad:
        with tarfile.open('/root/backups/b1229/batch3-%d.tgz'%time.time(),'w:gz') as z:
            for p in W: z.add(p)
        for p,h in W.items(): open(p,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN')
