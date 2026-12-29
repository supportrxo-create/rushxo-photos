G=[];T=[];I=[]
def g(*a): G.append(a)
g('gat','gatwick-north-or-south-terminal','Gatwick North or South Terminal? How to Check and Why It Matters','Not sure which Gatwick terminal you need? How to check, what to do if you arrive at the wrong one, and how it affects your taxi.','Gatwick North or South Terminal?','''
Gatwick has two terminals, North and South. They are close together, but they have separate forecourts, check-in halls and arrivals doors. Your driver needs to know which one you want.
## How to check your terminal
- Look at your booking confirmation or boarding pass, where the terminal is usually shown as N or S.
- Check your airline's website a day before you fly.
- Search your flight number on the [Gatwick Airport website](https://www.gatwickairport.com/).
Do not rely on last year's trip. Airlines sometimes change terminal, and one airline may use different terminals for different flights.
## Went to the wrong one?
It happens often and is easy to fix. A free shuttle train links the two terminals day and night. The ride takes about two minutes. With walking and waiting, allow around 15 minutes.
## What it means for your taxi
|Journey|What to tell us
|Flying out|The terminal, airline and flight time
|Landing|The flight number and the city you are flying from
|Meeting someone|Their flight number, not only the time
|Coming by train|The station is at South Terminal, even if your flight is from North
## Two flights, two terminals
If you land at one terminal and leave from the other, allow time for passport control, bags and security again. Unless both flights are on one ticket, the second airline may not help if you miss it.
## Leaving on time
The two terminals are only minutes apart by road, so the drive is almost the same. Use the [Gatwick leave-home planner](/tools/gatwick-leave-home-planner/) to work out your start time.
''')
g('gat','gatwick-special-assistance-by-taxi','Gatwick Special Assistance: Planning Your Trip by Taxi','Flying from Gatwick with a wheelchair, a hidden disability or limited mobility? How to join up airport assistance and your taxi.','Gatwick special assistance: planning the trip by taxi','''
Two separate teams look after you on the way to a flight: the taxi company and the airport's Assisted Travel team. Neither can see the other's booking, so a little planning helps them meet in the middle.
## Book airport help through your airline
Ask your airline or travel agent for assistance at least 48 hours before you fly. You can still ask on the day, but you may have to wait. If your condition changes from day to day, book for a bad day.
## Tell the taxi company separately
- Do you transfer to a car seat, or stay in your wheelchair?
- Is the wheelchair folding or powered, and roughly how heavy is it?
- Do you need help to the door, or only to the kerb?
- Are you bringing an assistance dog?
- Is there anything that makes a journey harder, such as noise or sudden changes?
A wheelchair-accessible vehicle is not always free at short notice, so ask when you book your flight.
## Where the two meet
Gatwick has Assisted Travel receptions at the drop-off points of both terminals. Tell the driver to take you there. Check that somebody is with you, or that the reception knows you have arrived, before the car leaves.
## Allow more time
Add at least 30 minutes to your usual plan. This gives you time to register, move at your own pace and get medicines or equipment through security. The [leave-home planner](/tools/gatwick-leave-home-planner/) has an assistance option.
## Coming home
Airport staff can usually help you from the aircraft to arrivals. Assisted passengers may leave the plane last, so do not worry if you are later than others on the flight. Your taxi booking should show the flight number and a note about assistance, so the driver knows why.
## Hidden disabilities
Gatwick takes part in the Hidden Disabilities Sunflower scheme. Wearing the lanyard tells staff that you may need more time or a clearer explanation.
''')
T=[
('gat','gatwick-leave-home-planner','Gatwick Leave-Home Planner: When Should You Set Off?','Work out when to leave for Gatwick from your drive time, flight type, bags and the time of day. Free and quick to use.','What time should you leave for Gatwick?','Enter your flight and your normal drive time. The planner adds more time if you would be on the road in the rush hour.','''
<label>Flight departs<input id="t" type="time" value="10:30"></label>
<label>Normal drive to Gatwick (minutes)<input id="d" type="number" min="1" value="60"></label>
<label>Flight<select id="f"><option value="120">Short-haul</option><option value="180">Long-haul</option></select></label>
<label>Hold bags<select id="b"><option value="0">No</option><option value="15" selected>Yes</option></select></label>
<label>Special assistance<select id="s"><option value="0">No</option><option value="30">Yes</option></select></label>
<label>Day<select id="w"><option value="1">Monday to Friday</option><option value="0">Weekend</option></select></label>''','''
var t=M('t'),d=+V('d');if(t===null)return'Enter your flight time.';if(!(d>0))return'Enter your normal drive time in minutes.';var at=t-(+V('f'))-(+V('b'))-(+V('s')),x=Math.max(10,Math.round(d*0.15)),busy=false,l=at-d-x;if(V('w')==='1'){var a=((l%1440)+1440)%1440,e=a+d+x;if((a<570&&e>390)||(a<1140&&e>930)||e>1830){busy=true;x=Math.max(20,Math.round(d*0.4));l=at-d-x}}return'<strong>Leave home by '+F(l)+'</strong><ul><li>Drive: '+d+' minutes, plus '+x+' spare'+(busy?' for the rush hour':'')+'</li><li>Be at the terminal by '+F(at)+'</li><li>Flight departs '+F(t)+'</li></ul>';''','''
## What the planner allows
It starts with two hours at the airport for short-haul and three for long-haul. It then adds 15 minutes for hold bags and 30 minutes for special assistance. Your airline's advice always comes first.
## Rush hour on the M23 and M25
On weekdays, a trip that touches 6.30am to 9.30am or 3.30pm to 7pm gets a bigger margin. If the M25 is part of your route, check for closures the evening before.
## Before you go
Check [which terminal you need](/blog/gatwick-north-or-south-terminal/). If you need help at the airport, read our guide to [special assistance](/blog/gatwick-special-assistance-by-taxi/).
'''),
('ltt','luggage-and-vehicle-picker','Luggage and Vehicle Picker: Which Taxi Size Do You Need?','Tell us how many people, cases and extras you have and see which size of vehicle should fit. Free tool for Luton transfers.','Which size of taxi do you need?','Count your people and your bags. The picker suggests the smallest vehicle that should take both.','''
<label>Passengers, babies included<input id="p" type="number" min="1" max="16" value="4"></label>
<label>Large cases<input id="l" type="number" min="0" max="30" value="3"></label>
<label>Cabin bags<input id="c" type="number" min="0" max="30" value="2"></label>
<label>Pushchairs or folded wheelchairs<input id="w" type="number" min="0" max="6" value="0"></label>
<label>Golf bags or skis<input id="g" type="number" min="0" max="12" value="0"></label>''','''
var p=+V('p'),n=+V('l')+(+V('w'))+(+V('g'))+Math.max(0,+V('c')-p)*0.5;if(!(p>=1))return'Enter the number of passengers.';var k=[['Saloon',4,2],['Estate',4,4],['MPV',6,4],['V-Class',7,5]],i;for(i=0;i<k.length;i++)if(p<=k[i][1]&&n<=k[i][2])return'<strong>Suggested: '+k[i][0]+'</strong><p>It takes up to '+k[i][1]+' passengers and about '+k[i][2]+' large cases. Your load counts as about '+(Math.ceil(n*2)/2)+' large cases.</p>'+(p===k[i][1]&&n===k[i][2]?'<p>This is a full load. If any case is extra large, choose the next size up.</p>':'');return'<strong>Ask us about a larger vehicle or two cars</strong><p>'+p+' passengers with about '+(Math.ceil(n*2)/2)+' large cases is more than our V-Class normally takes. Send us the list and we will suggest the best option.</p>';''','''
## How the picker counts
Each passenger can keep one small cabin bag with them. Extra cabin bags count as half a case. Pushchairs, folded wheelchairs, golf bags and skis each count as one large case.
## What it cannot know
Cases vary in size, and boots vary between models. If you have anything long, heavy or fragile, tell us its measurements. Child seats also use up a seat each, and can reduce the space beside them.
## Check the vehicles
See the full list on [our fleet page](/fleet/). For packing advice, read the [luggage guide](/guides/luton-taxi-with-luggage-guide/).
'''),
('ban','which-airport-from-banbury','Which Airport From Banbury? Compare Fares and Drive Times','Compare airports from Banbury by flight price and drive time. Enter the fares you have found and see which one really works out best.','Which airport should you use from Banbury?','Banbury has several airports within about two hours. Enter the fares you have found, and say what an hour of your time is worth.','''
<label>People travelling<input id="n" type="number" min="1" max="8" value="2"></label>
<label>Value of one hour, per person (&pound;)<input id="v" type="number" min="0" value="10"></label>
<label>Birmingham fare (&pound; each)<input id="f0" type="number" min="0"></label>
<label>Heathrow fare (&pound; each)<input id="f1" type="number" min="0"></label>
<label>Luton fare (&pound; each)<input id="f2" type="number" min="0"></label>
<label>East Midlands fare (&pound; each)<input id="f3" type="number" min="0"></label>
<label>Stansted fare (&pound; each)<input id="f4" type="number" min="0"></label>
<label>Gatwick fare (&pound; each)<input id="f5" type="number" min="0"></label>''','''
var A=[['Birmingham',50],['Heathrow',70],['Luton',75],['East Midlands',75],['Stansted',110],['Gatwick',120]],n=Math.max(1,+V('n')||1),v=+V('v')||0,r=[],i;for(i=0;i<6;i++)if(V('f'+i)!==''){var f=n*V('f'+i),h=n*v*A[i][1]/60;r.push([A[i][0],A[i][1],f,f+h])}if(!r.length)return'Enter at least one fare. Leave an airport empty if it has no flight for you.';r.sort(function(a,b){return a[3]-b[3]});var s=r.map(function(x){return'<li>'+x[0]+': fares &pound;'+x[2].toFixed(2)+', about '+x[1]+' minutes drive, score &pound;'+x[3].toFixed(2)+'</li>'}).join('');return'<strong>'+(r.length>1?'Best overall: ':'Only fare entered: ')+r[0][0]+'</strong><p>Lowest score first. The score is the fares plus the value of your drive time, one way.</p><ol>'+s+'</ol>';''','''
## Drive times used
|Airport|Distance from Banbury|Clear-road drive
|[Birmingham](/banbury-to-birmingham-airport-taxi/)|About 40 miles|50 minutes
|[Heathrow](/banbury-to-heathrow-airport-taxi/)|About 67 miles|1 hour 10 minutes
|[Luton](/banbury-to-luton-airport-taxi/)|About 60 miles|1 hour 15 minutes
|[East Midlands](/banbury-to-east-midlands-airport-taxi/)|About 62 miles|1 hour 15 minutes
|[Stansted](/banbury-to-stansted-airport-taxi/)|About 95 miles|1 hour 50 minutes
|[Gatwick](/banbury-to-gatwick-airport-taxi/)|About 110 miles|2 hours or more
Rush hour adds to all of these, especially on the M40 and M25.
## What to add yourself
The score does not include the cost of getting there. Add your train tickets, parking or [taxi price](/book/) before you decide. A dearer flight from Birmingham can still win once everyone's journey is counted.
## When price is not everything
Heathrow has the widest choice of long-haul flights. Birmingham is the shortest drive, which matters for a 6am departure or a late landing.
'''),
('wfc','wedding-car-time-planner','Wedding and Event Car Time Planner: Build Your Car Schedule','Plan wedding or event cars from the ceremony time backwards, including a second trip for bridesmaids or guests.','Wedding and event car time planner','Start from the moment you must arrive. The planner works backwards, and can include one car making two trips.','''
<label>Ceremony or event starts<input id="t" type="time" value="14:00"></label>
<label>Arrive this early (minutes)<input id="e" type="number" min="0" value="15"></label>
<label>Drive to the venue (minutes)<input id="d" type="number" min="1" value="25"></label>
<label>Time to get into the car (minutes)<input id="l" type="number" min="0" value="10"></label>
<label>Trips with the same car<select id="n"><option value="1">One</option><option value="2">Two (guests first, then the couple or VIP)</option></select></label>
<label>Photo stop on the way (minutes)<input id="p" type="number" min="0" value="0"></label>''','''
var t=M('t'),d=+V('d');if(t===null)return'Enter the start time.';if(!(d>0))return'Enter the drive time.';var x=Math.max(10,Math.round(d*0.25)),e=+V('e')||0,l=+V('l')||0,p=+V('p')||0,arr=t-e,go=arr-d-x-p,car=go-l,o='';if(V('n')==='2'){var b=car-x-d,a=b-5,g=a-d-x,c=g-l;o='<li>'+F(c)+' Car arrives for the first group</li><li>'+F(g)+' First group leaves</li><li>'+F(a)+' First group at the venue</li><li>'+F(b)+' Car sets off back</li>';car=c<car?car:car}return'<strong>'+(o?'First car needed at '+F(car-x-d-5-d-x-l):'Car needed at '+F(car))+'</strong><ul>'+o+'<li>'+F(car)+' Car ready for '+(o?'the couple or VIP':'you')+'</li><li>'+F(go)+' Leave</li>'+(p?'<li>Photo stop: '+p+' minutes</li>':'')+'<li>'+F(arr)+' Arrive, with '+x+' minutes of spare driving time included</li><li>'+F(t)+' Start</li></ul>';''','''
## Why it works backwards
Everything on the day leads to one fixed moment. Counting back from it shows whether one car can really make two trips, or whether you need a second car.
## Spare time is built in
Each drive gets at least 10 extra minutes, or a quarter more if the drive is long. Saturday traffic, narrow lanes and long dresses all need it.
## Details to send with your booking
- Both addresses, plus the exact entrance at the venue
- Who travels in each car, and in what order
- A contact who is not the bride, groom or guest of honour
- When and where the cars are needed afterwards
Ready to arrange it? Send the schedule through the [booking page](/booking/).
'''),
('rx','meeting-day-planner','Multi-Meeting Day Planner: Check Your Travel Time Between Meetings','Add up to four meetings and see where your day is too tight, when to leave each one and when your car should arrive.','Multi-meeting day planner','Add up to four meetings in order. The planner shows when to leave for each one, and warns you if the gap is too short.','''
<label>Drive to the first meeting (minutes)<input id="d1" type="number" min="0" value="45"></label>
<label>Spare time before each meeting (minutes)<input id="b" type="number" min="0" value="10"></label>
<div class="legs"><p class="lh"><span>Starts</span><span>Length (mins)</span><span>Drive to it (mins)</span></p>
<p><input id="t1" aria-label="Meeting 1 start" type="time" value="09:30"><input id="m1" aria-label="Meeting 1 length" type="number" min="1" value="60"><span class="fst">From above</span></p>
<p><input id="t2" aria-label="Meeting 2 start" type="time" value="11:30"><input id="m2" aria-label="Meeting 2 length" type="number" min="1" value="45"><input id="d2" aria-label="Drive to meeting 2" type="number" min="0" value="30"></p>
<p><input id="t3" aria-label="Meeting 3 start" type="time"><input id="m3" aria-label="Meeting 3 length" type="number" min="1"><input id="d3" aria-label="Drive to meeting 3" type="number" min="0"></p>
<p><input id="t4" aria-label="Meeting 4 start" type="time"><input id="m4" aria-label="Meeting 4 length" type="number" min="1"><input id="d4" aria-label="Drive to meeting 4" type="number" min="0"></p></div>''','''
var b=+V('b')||0,end=null,h='',bad=0,i,n=0,first=null;for(i=1;i<5;i++){var t=M('t'+i);if(t===null)continue;if(end!==null&&t<end-720)t+=1440;var d=+V('d'+i)||0,m=+V('m'+i)||60,go=t-d-b;if(first===null)first=go;var gap=end===null?null:go-end;h+='<li>Meeting '+i+' at '+F(t)+': '+(gap!==null&&gap<0?'<b>'+(-gap)+' minutes too tight</b>':'leave by '+F(go)+(gap===null?'':', '+gap+' minutes free first'))+'</li>';if(gap!==null&&gap<0)bad++;end=t+m;n++}if(!n)return'Enter at least one meeting time.';return'<strong>'+(bad?bad+(bad>1?' gaps are':' gap is')+' too tight':'Your day works')+'</strong><p>Car needed at '+F(first)+'. Last meeting ends at '+F(end)+'.</p><ul>'+h+'</ul>';''','''
## When a gap is too tight
Try moving the shorter meeting to a call, changing the order, or meeting halfway. Keeping one car for the day also removes the wait between journeys, but it cannot make London traffic faster.
## Set realistic drive times
Use a map app set to the day and hour of each journey. Midday drives across central London can take as long as the rush hour.
## One car or several?
A car kept for the day suits three or more stops, confidential calls and heavy samples. For two meetings a long way apart in time, separate bookings may cost less. Planning for someone else? See our [Heathrow pickup guide for PAs](/blog/heathrow-terminal-pickup-guide-for-executives.html), or work out the wider cost with the [travel budget calculator](/tools/business-travel-budget-calculator.html).
'''),
]
# (site, file, anchor heading after which the block must NOT go, body)
I=[
('ltt','guides/book-a-luton-taxi-in-advance/index.html','Your questions answered','''
## How early to book, by type of trip
|Your journey|A sensible time to book
|A daytime trip for one or two people|A day or two ahead
|A pickup between midnight and 6am|Several days ahead
|School holidays and bank holidays|As soon as you have flights
|Child seats or a larger vehicle|As soon as you have flights
|A cruise or wedding|Several weeks ahead
Three hours is the minimum online. Booking earlier gives you more choice of vehicle.
## Have these ready
- The flight number, date and terminal door you prefer for drop-off
- The full address with postcode, and any gate code
- The number of people, large cases and cabin bags
Not sure about the size? Use the [luggage and vehicle picker](/tools/luggage-and-vehicle-picker/).
'''),
('ltt','guides/luton-airport-flight-delays-and-your-taxi/index.html','Your questions answered','''
## What to do in each case
|What happened|What to do
|A short delay|Nothing. We follow the flight number
|You were moved to another flight|Send us the new flight number straight away
|The flight was cancelled|Tell us before the pickup time, then send the new plan
|The flight was diverted|Message us with the airport where you landed. It is a new journey, so ask for the price
|Your bag is missing|Send a short message, then report it before you leave the hall
## A message you can copy
"Booking reference, name, old flight number, new flight number, new landing time." Those five details are enough for us to change the pickup.
Landing much later than planned? Check that someone at home can let you in, and keep your phone charged for the driver's call.
'''),
('wfc','blog/uk-eta-visa-guide-visitors.html','Book your transfer','''
## What an ETA is
An Electronic Travel Authorisation is permission to travel to the UK for a short visit. It is linked to your passport. Many visitors who do not need a visa must have one, including babies and children. Since 25 February 2026, airlines and ferry companies can refuse to carry passengers who should have one and do not.
## Key facts, checked December 2026
|Question|Answer
|How much is it?|£20 each, since 8 April 2026
|How long does it last?|Two years, or until your passport expires if that is sooner
|When should I apply?|At least three working days before you travel
|Where do I apply?|The UK ETA app or [GOV.UK](https://www.gov.uk/eta)
|Does it guarantee entry?|No. The border officer still decides
## Common mistakes
- Using a copycat website that charges more than the official fee.
- Applying with one passport and travelling on another.
- Forgetting the children. Every traveller needs their own.
- British dual nationals applying for an ETA. They cannot get one, and should travel on a British passport or with a Certificate of Entitlement.
## Arriving for a cruise
Joining a ship at Southampton usually means passing through UK border control first, so check the rules for your nationality. Leave a generous gap between landing and boarding.
'''),
('wfc','blog/do-you-need-to-tip-uk.html','Book your transfer','''
## A quick guide by place
|Where|What people usually do
|Restaurant with table service|About 10 to 12.5%, unless service is already on the bill
|Café or counter service|Nothing expected. Some people leave small change
|Pub, ordering at the bar|Nothing expected
|Hotel porter|A pound or two per bag, if you wish
|Taxi or private hire|Round up, or up to about 10% for extra help
|Tour guide|Optional, and more common on private tours
## Look for "service included"
Many London restaurants add an optional service charge. If it is on the bill, you do not need to add more. You can ask for it to be removed if you were unhappy with the service.
## Cash or card?
Card machines sometimes ask for a tip before you pay. You can choose "no tip" without being rude. Drivers and porters may prefer cash, so a few pound coins are useful.
## Different from home?
Visitors from the United States often tip more than is expected here. Visitors from countries without tipping do not need to feel awkward. A polite thank you is always welcome.
'''),
('ban','blog/airport-taxi-vs-train-tickets-for-groups/index.html','Fixed price, before you travel','''
## A five-minute way to compare
|Add up for the train|Add up for the car
|One ticket for each person|One price for the car
|Getting to Banbury station, or parking there|Nothing: it starts at your door
|Tube, coach or shuttle at the other end|Nothing: it ends at the terminal
|Food and waiting time between connections|A stop on the way, if you ask for one
Divide both totals by the number of people. That gives you a fair figure for each person.
## Railcards can change the answer
Check for a railcard or a group discount before you decide. Advance tickets can be good value, but they usually tie you to one train. If your flight home is late, find out what a new ticket would cost.
## Think about the return leg too
Going out at midday by train and coming home at 1am by car is a perfectly good plan. You do not have to use the same transport both ways.
Still choosing where to fly from? Try [which airport from Banbury](/tools/which-airport-from-banbury/).
'''),
('ban','blog/five-journeys-people-in-banbury-book-a-taxi-for/index.html','Fixed price, before you travel','''
## What to tell us for each one
|Journey|The detail that matters most
|Early airport run|Flight number, terminal and check-in time
|Cruise port|Ship name, terminal and boarding slot
|Silverstone|Which gate you need, and when you want to leave
|Group or heavy luggage|The number of large cases, not just the number of people
|Another station|The train time, so we can allow for traffic
## The one people forget
Think about the journey home when you book the journey out. Race days, late flights and ship arrivals all bring everyone out at the same moment. Having the return already arranged saves a long wait.
Flying from somewhere new? Compare your options with [which airport from Banbury](/tools/which-airport-from-banbury/).
'''),
('rx','blog/heathrow-terminal-pickup-guide-for-executives.html','','''
## If plans change on the day
|Change|What to send
|Earlier or later flight|New flight number and landing time
|Different passenger|Full name and mobile, plus the name for the board
|Extra stop|Full address and how long it will take
|Terminal change|New terminal, and whether bags are checked in
|Cancelled trip|Booking reference and who should be invoiced
Send one message with every change, not several small ones. It avoids the driver acting on half the plan.
## A briefing note you can copy
"Passenger, mobile, flight number, landing time, terminal, large cases, destination, meeting time, invoice reference." Keep it to one block of text, so it can be forwarded to the driver as it is.
## Brief your executive as well
- The driver's name and the registration, once you have them
- Where to meet, and what the name board will say
- Who to call if they cannot find each other
Meetings straight after landing? Check the gaps with our [multi-meeting day planner](/tools/meeting-day-planner/).
'''),
('gat','blog/gatwick-airport-taxi-tips/index.html','Popular trips','''
## Check the terminal twice
Many mix-ups at Gatwick come from the terminal, not the time. Read [North or South Terminal?](/blog/gatwick-north-or-south-terminal/) and put the right one on your booking.
## Set off at the right time
Use the [leave-home planner](/tools/gatwick-leave-home-planner/). It adds extra time if you would be on the M23 or M25 in the weekday rush.
## Need help at the airport?
Assistance is booked through your airline, not through your taxi. Our guide to [special assistance](/blog/gatwick-special-assistance-by-taxi/) explains how to join the two together.
'''),
]
