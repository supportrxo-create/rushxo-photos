#!/usr/bin/env python3
"""WFC thin-page enrichment: inserts a content section (id wfcenrich1229) before
</main> on 15 thin pages (stations hub + 5 stations, 8 cities, the Kings
Cross/Euston to Southampton/Heathrow bridge page). Content written via DeepSeek
from verifiable UK transport facts; no prices, approved service claims only.
Idempotent: pages already containing wfcenrich1229 are skipped.
Undo: /root/px/wfcenrich1229.jsonl"""
import os, json, sys

APPLY = '--apply' in sys.argv
ROOT = '/var/www/woodfordchauffeurcars.co.uk'

EN = {}

EN['/stations/euston/'] = """<h2>Who books a chauffeur from Euston</h2>
<p>Euston is the London terminus for Avanti West Coast, with long-distance services from Birmingham, Manchester, Liverpool, Glasgow and Edinburgh. It is also served by London Overground and the Underground's Victoria and Northern lines, and sits on Euston Road within walking distance of <a href="/stations/kings-cross/">Kings Cross</a> and St Pancras. Passengers stepping off a four-hour train from Glasgow or a busy Avanti service from Manchester are often heading straight on: to Heathrow or Gatwick for an onward flight, to a hotel in central London, or south to Southampton for a cruise sailing the same day or the next morning. A pre-booked car removes the uncertainty of finding a taxi after a long journey with luggage.</p>
<h2>Euston to the London airports</h2>
<p>For Heathrow, the drive typically heads west out of central London towards the M4 corridor; for Gatwick, the route runs south towards the A23 and M23; for Southampton and the south coast, the M3 and then the M27 are the usual corridors. These are well-established trunk routes, but journey times vary with traffic, roadworks and the time of day, so we never quote a promise of an exact duration. What is fixed is the fare you agree when you book. For a fuller picture of airport runs from central London, see our <a href="/hubs/london-airports/">London airport transfers</a> pages.</p>
<h2>Euston to Southampton cruises</h2>
<p>Euston is a natural rail-to-ship connection for cruise passengers arriving from the north and the Midlands. A car waiting at the station means a direct run down the M3 and M27 to the Southampton cruise terminals, with luggage already loaded and no second taxi or coach transfer to arrange. If you are sailing from Southampton, our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page covers the service, and the <a href="/southampton-cruise-terminal-postcodes.html">Southampton cruise terminal postcodes</a> guide helps you confirm which terminal your ship uses before you book.</p>
<h2>Luggage, groups and pets</h2>
<p>All fares are whole-car, so the price is the same whether one passenger or a full car travels. Luggage space depends on the car class: a standard saloon suits a couple with a case each, while larger vehicles carry more cases, cabin bags and golf or ski bags for groups. Vans and people carriers are available when a family or party is travelling together with heavier luggage. Well-behaved pets are accepted &mdash; mention them when you book so the right car is sent. If you need assistance with mobility equipment or extra space, say so at the time of booking.</p>
<h2>Questions we are asked about Euston pickups</h2>
<h3>How does the meet work?</h3>
<p>Your driver meets you inside the station with a name board. The exact meeting point is confirmed by message before your train arrives, so you know where to look after stepping off the platform.</p>
<h3>What if my train is late?</h3>
<p>We track your inbound service. If it runs late, the driver adjusts the pickup accordingly and confirms the meeting point by message once you are close to arriving.</p>
<h3>Can it be booked for an early sailing?</h3>
<p>Yes. Early Southampton departures can be planned around your train's arrival, with the fare agreed when you book. See the wider <a href="/stations/">London station transfers</a> section for other termini.</p>"""

EN['/stations/kings-cross/'] = """<h2>Who books a chauffeur from Kings Cross</h2>
<p>Kings Cross is the LNER terminus for East Coast services from Leeds, York, Newcastle and Edinburgh. It is also served by Thameslink and six Underground lines through the Kings Cross St Pancras interchange, and St Pancras International sits directly across the road. Passengers arriving off a long East Coast train are often travelling onwards: to Heathrow or Gatwick for a flight, to Southampton for a cruise, or to a meeting in the City or West End. A pre-booked licensed private hire car waiting on arrival avoids the taxi rank and the luggage shuffle across a busy station frontage.</p>
<h2>Kings Cross to the airports</h2>
<p>For Heathrow, the drive generally heads west out of central London towards the A40 and M4 side. For Gatwick, the usual corridor runs south towards the A23 and M23; for Southampton and the south coast, the M3 and then the M27. These are standard trunk routes, but journey times vary with traffic, roadworks and time of day, so we do not promise an exact duration. The fare is fixed when you book. Our <a href="/hubs/london-airports/">London airport transfers</a> pages give more detail on airport runs from central London.</p>
<h2>Eurostar next door at St Pancras</h2>
<p>St Pancras International is directly opposite Kings Cross, which makes the two stations a natural pair for onward travel. Passengers connecting between an East Coast train and a Eurostar service, or arriving internationally and continuing north, can be collected at one and dropped at the other in minutes &mdash; or driven onward to an airport or cruise port. See our <a href="/stations/st-pancras-eurostar/">St Pancras Eurostar</a> page for international arrivals. Nearby <a href="/stations/euston/">Euston</a> is a short walk west along Euston Road and serves Avanti West Coast routes.</p>
<h2>Luggage, groups and pets</h2>
<p>Fares are whole-car, not per person, so a single traveller and a full car pay the same agreed price. Luggage capacity depends on the car class: a saloon suits a couple with a case each, while larger cars and people carriers take more cases, cabin bags and bulky items for groups travelling together. Well-behaved pets are accepted &mdash; tell us when booking so the right vehicle is allocated. If you have mobility equipment or need extra room, mention it at the time of booking.</p>
<h2>Questions we are asked about Kings Cross pickups</h2>
<h3>How does the meet work?</h3>
<p>The driver meets you inside the station with a name board. Because Kings Cross is a large, busy terminus, the exact meeting point is confirmed by message before your train arrives.</p>
<h3>What if my train is late?</h3>
<p>We track your inbound train. If it runs late, the driver adjusts the pickup and confirms the meeting point by message as you approach the station.</p>
<h3>Can I connect to a cruise?</h3>
<p>Yes. Kings Cross to Southampton is a common rail-to-ship run; see our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page. For other termini, see <a href="/stations/">London station transfers</a>.</p>"""

EN['/stations/st-pancras-eurostar/'] = """<h2>Arriving on Eurostar</h2>
<p>St Pancras International is the Eurostar terminus, with services from Paris, Brussels, Lille and Amsterdam. It also hosts East Midlands Railway, Thameslink and Southeastern high-speed services, and adjoins <a href="/stations/kings-cross/">Kings Cross</a>. After passport control and baggage reclaim, the station frontage can be crowded and the taxi queue unpredictable. That is why many Eurostar passengers pre-book a car: a licensed private hire driver waits with a name board, the fare is fixed at the time of booking, and there is no scramble for a taxi with cases after a long journey. Full details of the service are on our <a href="/st-pancras-eurostar-chauffeur-transfers-london/">St Pancras Eurostar chauffeur transfers</a> page.</p>
<h2>St Pancras to the airports</h2>
<p>For Heathrow, the drive typically heads west out of central London towards the M4 corridor. Gatwick is reached south via the A23 and M23. Luton lies north up the M1 corridor, and Stansted to the north-east via the M11. These are well-known trunk routes, but journey times vary with traffic, roadworks and the time of day, so we do not promise an exact duration &mdash; the fare, however, is agreed when you book. See our <a href="/hubs/london-airports/">London airport transfers</a> pages for more on airport runs.</p>
<h2>Eurostar to a Southampton cruise</h2>
<p>For passengers arriving from Paris or Brussels and sailing from Southampton, St Pancras is a practical rail-to-ship starting point: a direct car run down the M3 and M27 to the cruise terminals, with luggage loaded once and no second transfer to arrange. Our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page covers the service, and the <a href="/southampton-cruise-terminal-postcodes.html">Southampton cruise terminal postcodes</a> guide helps you confirm your ship's terminal before booking.</p>
<h2>Luggage, groups and pets</h2>
<p>All fares are whole-car, so the agreed price covers the vehicle rather than each passenger. Luggage space depends on the car class: a saloon suits a couple with a case each, while larger cars and people carriers carry more cases, cabin bags and bulky items for groups travelling together. Well-behaved pets are accepted &mdash; mention them when you book so the right car is sent. If you need extra room for mobility equipment, say so at the time of booking.</p>
<h2>Questions we are asked about Eurostar pickups</h2>
<h3>Where does the driver meet Eurostar arrivals?</h3>
<p>The driver meets you inside the station with a name board. Because St Pancras is large and busy, the exact meeting point is confirmed by message before your train arrives.</p>
<h3>What if my train is delayed?</h3>
<p>We track your inbound service. If it runs late, the driver adjusts the pickup and confirms the meeting point by message as you approach the station.</p>
<h3>Can it be booked for early departures from St Pancras?</h3>
<p>Yes. Early Eurostar check-in times can be planned around, with the fare agreed when you book. For other termini, see <a href="/stations/">London station transfers</a>.</p>"""

EN['/stations/waterloo/'] = """<h2>Who books a chauffeur from Waterloo</h2>
<p>Waterloo is the terminus for South Western Railway and one of Britain's busiest stations, with four Underground lines &mdash; the Bakerloo, Jubilee, Northern and Waterloo &amp; City &mdash; serving it directly. That combination makes it a natural arrival point for two quite different kinds of passenger. The first is the South Bank itself: hotels, offices and venues within walking distance of the concourse, where a car meeting you at the station removes the need to wrestle luggage through the Underground or queue for a taxi. The second is the connecting passenger &mdash; someone arriving from Southampton, Winchester, Woking, Guildford, Portsmouth or the wider south west who is heading onward to an airport or a cruise terminal rather than into central London.</p>
<p>If you are staying locally, the car collects you at the station and takes you the short distance to your hotel. If you are travelling further, you are already in the vehicle with your cases loaded once, rather than changing modes again.</p>
<h2>Waterloo to the airports</h2>
<p>The onward road corridors from Waterloo are well established. Heathrow sits to the west, reached by the A4 and M4 side of the network. Gatwick is south, via the A23 and M23. Southampton is west and south-west, following the M3 and then the M27. All of these are subject to traffic, and journey times vary considerably with the time of day &mdash; we agree a fixed fare when you book and track your train so the car is ready when you are.</p>
<p>You can see the full range of airport work on our <a href="/hubs/london-airports/">London airport transfers</a> page, and the wider station network on our <a href="/stations/">London station transfers</a> hub. Passengers arriving into <a href="/stations/paddington/">Paddington</a> face the same onward choices from the west side of the city.</p>
<h2>Waterloo and Southampton cruises</h2>
<p>South Western Railway runs direct trains from Waterloo to Southampton, so the rail leg is straightforward. The question is what happens at the other end. A car takes you door to terminal with luggage loaded once at Waterloo and unloaded at the ship, rather than a second taxi or a walk with cases from the station. Our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page covers the service in full, and the <a href="/southampton-cruise-terminal-postcodes.html">Southampton cruise terminal postcodes</a> guide is useful for confirming which terminal your sailing uses.</p>
<h2>Luggage, groups and pets</h2>
<p>Waterloo arrivals often carry more than a weekend bag. We provide cars for groups and luggage, so a family or a small party travelling together stays in one vehicle with everything aboard. The fare is agreed in advance for the whole car, not per person, which keeps costs predictable for larger bookings. Pets are accepted &mdash; tell us when you book so the right vehicle is sent. Every journey is pre-booked licensed private hire.</p>
<h2>Questions we are often asked</h2>
<h3>How do we meet at Waterloo?</h3>
<p>Your driver meets you inside the station with a name board. The exact meeting point is confirmed by message before your arrival, so you know where to look rather than searching the concourse.</p>
<h3>What if my train is late?</h3>
<p>We track the train. If it runs late, the driver adjusts, and your fixed fare is unaffected.</p>
<h3>Can you collect us for an early flight?</h3>
<p>Yes. Early departures are booked in advance like any other journey, with flight tracking applied on airport pickups and the same name-board meet at the station.</p>"""

EN['/stations/paddington/'] = """<h2>Who books a chauffeur from Paddington</h2>
<p>Paddington is the Great Western Railway terminus, handling trains from Reading, Oxford, Bristol, Bath, South Wales and the West Country. The Elizabeth line and the Heathrow Express also run from it, and four Underground lines serve the station. Passengers arriving from the west often have a hotel booked in Bayswater or Lancaster Gate, both a short drive away, and prefer a car to a taxi rank or a Tube change with cases. Others are passing through &mdash; off a train from Bristol or Oxford and straight on to an airport or a cruise.</p>
<p>Either way, the pattern is the same: pre-booked licensed private hire, a driver waiting inside the station with a name board, and the meeting point confirmed by message before you arrive.</p>
<h2>Paddington to the airports</h2>
<p>Heathrow is the natural run from Paddington, heading west on the A40 and M4 side of the network. The Heathrow Express exists, of course, but a chauffeur is door-to-door with luggage loaded once &mdash; useful for families, groups, and anyone whose flight leaves at an awkward hour. Gatwick lies south via the A23 and M23, and Southampton west and south-west along the M3 and M27. Traffic affects all of these, so we treat journey times as estimates rather than promises and agree your fixed fare at the time of booking.</p>
<p>Our <a href="/hubs/london-airports/">London airport transfers</a> page sets out the airport service, and the <a href="/stations/">London station transfers</a> hub covers the other termini. Passengers coming through <a href="/stations/waterloo/">Waterloo</a> on the south side have comparable onward options.</p>
<h2>Paddington to a Southampton cruise</h2>
<p>For a sailing from Southampton, the car goes direct down the M3 and M27, with no change of vehicle and no second handling of luggage. That matters on embarkation day, when timing at the terminal is tighter. Full details are on our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page, and the <a href="/southampton-cruise-terminal-postcodes.html">Southampton cruise terminal postcodes</a> guide helps you confirm the right terminal before you book.</p>
<h2>Luggage, groups and pets</h2>
<p>Great Western arrivals from the West Country and South Wales frequently bring substantial luggage. We supply cars for groups and luggage, so a party travels together in one vehicle with everything stowed. Fares are quoted for the whole car rather than per seat, which makes larger bookings simpler to budget. Pets are accepted &mdash; mention them when booking so we send a suitable car.</p>
<h2>Questions we are often asked</h2>
<h3>How does the station meet work?</h3>
<p>The driver waits inside Paddington with a name board. You receive a message confirming the exact meeting point before your train arrives.</p>
<h3>What happens if my train is delayed?</h3>
<p>We track the train and the driver adjusts to the actual arrival. Your fixed fare stands.</p>
<h3>Can you take a group with a lot of luggage?</h3>
<p>Yes. Tell us the number of passengers and cases when you book and we will send a vehicle sized for both.</p>"""

EN['/stations/'] = """<h2>How station transfers work</h2>
<p>A station transfer with Woodford Chauffeur Cars is pre-booked licensed private hire. Your driver meets you inside the station with a name board, and the exact meeting point is confirmed by message before you arrive, so there is no guesswork on a busy concourse. We track your train, so a late arrival is met with an adjusted pick-up rather than a missed one. The fare is fixed and agreed when you book, for the whole car rather than per person.</p>
<h2>Which terminus for which journey</h2>
<p>London's main-line termini each serve a distinct part of the country. If you are arriving into London and continuing by car &mdash; to a hotel, an airport or a cruise terminal &mdash; this is the quick map:</p>
<ul>
<li><a href="/stations/euston/">Euston</a> &mdash; the West Coast main line: Birmingham, Manchester, Liverpool and Glasgow.</li>
<li><a href="/stations/kings-cross/">Kings Cross</a> &mdash; the East Coast main line: Leeds, York, Newcastle and Edinburgh.</li>
<li><a href="/stations/st-pancras-eurostar/">St Pancras Eurostar</a> &mdash; Eurostar services and the East Midlands.</li>
<li><a href="/stations/waterloo/">Waterloo</a> &mdash; the south west, including Southampton, Winchester, Woking, Guildford and Portsmouth.</li>
<li><a href="/stations/paddington/">Paddington</a> &mdash; the Thames Valley and West Country: Reading, Oxford, Bristol, Bath and South Wales.</li>
</ul>
<p>Each page covers the local detail &mdash; who tends to arrive there, the onward road corridors, and the airport and cruise runs that follow.</p>
<h2>Station to ship</h2>
<p>Several of these termini feed directly into cruise departures from Southampton. Waterloo has direct South Western Railway services to the city, and Paddington connects by road down the M3 and M27. Either way, a car means door-to-terminal travel with luggage loaded once. See our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page for the service, and the <a href="/southampton-cruise-terminal-postcodes.html">Southampton cruise terminal postcodes</a> guide to confirm which terminal your sailing uses.</p>
<h2>Station to runway</h2>
<p>For flights, the onward run depends on the airport and the corridor. Heathrow sits west via the M4 side from Paddington and Waterloo; Gatwick is south via the A23 and M23; Southampton follows the M3 and M27. Times vary with traffic, and we plan around your train and your flight rather than promising exact minutes. Flight tracking applies on airport pickups. The full picture is on our <a href="/hubs/london-airports/">London airport transfers</a> page.</p>
<p>Groups and luggage are handled in one vehicle, the fare is agreed for the whole car, and pets are accepted when mentioned at booking.</p>"""

EN['/cities/lambeth/'] = """<h2>Airport transfers from Lambeth</h2>
<p>Gatwick is the natural airport run from this borough. The A23 runs through Brixton and Streatham and feeds towards the M23, so a car from Streatham, West Norwood or Brixton can be on its way south without crossing central London. Waterloo and the South Bank sit on the other side of the borough, where the river and the one-way systems add a little to the start of any journey. Heathrow means heading west, broadly the A4 and M4 side of things. How long any of these take depends entirely on the traffic on the day, which is why we agree a fixed fare when you book and track your flight on airport pickups. Full details of the airports we cover are on our <a href="/hubs/london-airports/">London airport transfers</a> page.</p>
<h2>Cruise connections from Lambeth</h2>
<p>Waterloo is the practical reason this borough works so well for Southampton sailings: South Western Railway runs direct trains from Waterloo to Southampton. If you would rather not manage suitcases on a train and along a platform, a pre-booked car collects you at your door and drives down the M3 and M27 to the terminal, with the luggage loaded once. Both are sensible options; the car suits groups, families and anyone with more than a cabin bag. See <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> for how the door-to-terminal runs work.</p>
<h2>Where we pick up in Lambeth</h2>
<p>Pickups range widely across the borough. On the South Bank there are the riverside hotels near Waterloo; in Vauxhall and Kennington it is mostly mansion blocks and flats; further out, Brixton and Streatham mean residential streets and family homes with a fair amount of luggage. If you are arriving into the capital by rail, our <a href="/stations/waterloo/">Waterloo station transfers</a> cover meet and greet with a name board inside the station. We also work across the river into <a href="/cities/southwark/">Southwark</a>, so a pickup just over Waterloo Bridge is no trouble at all. Brixton is the Victoria line terminus, which makes it a useful reference point for anyone giving directions from central London.</p>
<h2>Questions we are often asked</h2>
<h3>Can you collect us for an early flight from Streatham or Brixton?</h3>
<p>Yes. Pre-book the evening before and the car is at your door at the agreed time. We track the flight on airport pickups, and the fare is fixed when you book.</p>
<h3>Is there room for group luggage?</h3>
<p>Tell us the number of passengers and cases when booking and we will send a car with the space for both.</p>
<h3>Do you accept pets?</h3>
<p>Yes, pets are accepted. Let us know when you book so the driver arrives prepared.</p>"""

EN['/cities/southwark/'] = """<h2>Airport transfers from Southwark</h2>
<p>For Gatwick, the A23 and M23 give a straightforward run south from this side of London. London Bridge station also has direct Thameslink and Southern trains to Gatwick, which suits a light traveller, but a car is door-to-door with the luggage loaded once and no platform changes. London City Airport lies east, reached via the A200 and A2 side of the river, while Heathrow means heading west across town. Journey times vary with traffic, so we agree a fixed fare when you book rather than quoting a time we cannot guarantee. Our <a href="/hubs/london-airports/">London airport transfers</a> page sets out the airports we serve.</p>
<h2>Cruise runs to Southampton</h2>
<p>Southampton is a common booking from Southwark. A pre-booked car collects you from your door and takes the M3 and M27 down to the terminal, with the luggage loaded once and unloaded at the ship. If you are unsure which terminal your sailing uses, our guide to <a href="/southampton-cruise-terminal-postcodes.html">Southampton cruise terminal postcodes</a> will point you to the right one; full details of the service are on <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a>.</p>
<h2>Where we pick up in Southwark</h2>
<p>The borough stretches from the river to the southern suburbs, and pickups reflect that. Around London Bridge there are offices and hotels, with Borough Market and Guy's Hospital close to the station; along the riverside at Bermondsey and Rotherhithe there are flats and converted wharves. Further south, Peckham and Camberwell mean residential streets, and Dulwich brings larger family houses with the luggage to match. We also cover the neighbouring boroughs of <a href="/cities/lambeth/">Lambeth</a> across the river and <a href="/cities/lewisham/">Lewisham</a> to the south-east, so a pickup on the boundary is simple to arrange.</p>
<h2>Questions we are often asked</h2>
<h3>Can you meet us at London Bridge?</h3>
<p>Yes. We offer meet and greet with a name board, so the driver is waiting for you rather than the other way round.</p>
<h3>Do you handle early sailings?</h3>
<p>Yes. Book ahead and we will collect at the time you need to reach the terminal comfortably before departure.</p>
<h3>Can you take a group?</h3>
<p>Yes. We provide cars for groups and luggage; tell us numbers and cases when you book and we will send a suitable vehicle.</p>"""

EN['/cities/hackney/'] = """<h2>Airport transfers from Hackney</h2>
<p>Stansted is the natural airport run from this borough: the A10 heads north through Dalston and Stoke Newington towards the M11 corridor. London City Airport sits south-east, reached via the A12 past Hackney Wick. Heathrow is the long cross-town run west and Gatwick lies to the south; both are perfectly doable, but how long they take varies with the traffic, so we agree a fixed fare when you book and track your flight on airport pickups. The <a href="/hubs/london-airports/">London airport transfers</a> page covers the airports we serve in more detail.</p>
<h2>Who books with us in Hackney</h2>
<p>The London Overground is the borough's main rail network, and many of our customers use it daily but prefer a car when there is luggage involved. Shoreditch brings tech offices and hotels, with late finishes and early starts alike; Hoxton and Dalston are busy for evenings out and weekend trips. Families in Stoke Newington and Clapton book for airport runs with children and cases, and the studios around Hackney Wick generate a steady stream of equipment-and-crew journeys. We also work in neighbouring <a href="/cities/tower-hamlets/">Tower Hamlets</a> and <a href="/cities/newham/">Newham</a>, so pickups close to the borough boundary are routine.</p>
<h2>Cruise runs from Hackney</h2>
<p>For Southampton sailings we collect from your door and take the M25 and M3 down to the terminal, one car from start to finish with the luggage loaded once. It is a practical choice for groups and families who would rather not juggle cases between trains. See <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> for the details.</p>
<h2>Questions we are often asked</h2>
<h3>Can you collect for an early flight from Hackney?</h3>
<p>Yes. Pre-book and the driver will be at your address at the agreed time, with your flight tracked on the airport pickup.</p>
<h3>Is there space for groups and luggage?</h3>
<p>We provide cars for groups and luggage. Give us passenger and case numbers when booking and we will match the vehicle to the job.</p>
<h3>Do you take pets?</h3>
<p>Yes, pets are accepted. Mention it when you book so the driver knows.</p>"""

EN['/cities/newham/'] = """<h2>London City Airport on the doorstep</h2>
<p>London City Airport sits inside the borough at the Royal Docks, which makes it the shortest and simplest airport run we do from Newham. A pre-booked car collects you at your door and drops you at the terminal without the need to change trains. ExCeL London is on the dock edge, and we handle event transfers for exhibitors and visitors alike, with a fixed fare agreed when you book. Both are covered on our <a href="/hubs/london-airports/">London airport transfers</a> page.</p>
<h2>The other airports from Newham</h2>
<p>Stansted lies north up the M11. Gatwick means heading south via the Blackwall or Silvertown crossings and on to the A2 and M25. Heathrow is the long run west across London. Journey times vary with traffic, so we fix the fare when you book and track your flight on airport pickups rather than promising an exact time on the road.</p>
<h2>Who books with us in Newham</h2>
<p>Stratford is a major interchange with the Elizabeth line, Jubilee line and national rail, and its hotels and offices generate plenty of bookings. ExCeL exhibitors book cars for themselves, their teams and their samples; the Royal Docks apartments bring residents heading for early flights; and families across East Ham and Beckton book for holiday airport runs with luggage. Stratford's transport links make it a useful reference point for drivers collecting from the surrounding streets. We also work in neighbouring <a href="/cities/hackney/">Hackney</a> and <a href="/cities/tower-hamlets/">Tower Hamlets</a>.</p>
<h2>Cruise runs from Newham</h2>
<p>Southampton is reached by taking the M25 round to the M3 and down to the terminal. A pre-booked car means the luggage is loaded once and unloaded at the ship, which suits groups and families. Details are on our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page.</p>
<h2>Questions we are often asked</h2>
<h3>Can you collect us from ExCeL after an event?</h3>
<p>Yes. Pre-book a time and we will meet you at an agreed point with a name board, so you are not searching for the car in the crowds.</p>
<h3>Do you cover early flights from London City Airport?</h3>
<p>Yes. It is minutes away by car, and we will collect at the time you need.</p>
<h3>Is there room for group luggage?</h3>
<p>Yes. We provide cars for groups and luggage; tell us numbers and cases when booking and we will send a suitable vehicle.</p>"""

EN['/cities/tower-hamlets/'] = """<h2>Airport transfers from Tower Hamlets</h2>
<p>London City Airport is the local run. It sits just across the water on the A13 side, so a car from Canary Wharf, Limehouse or Wapping reaches the terminal without crossing the borough. For Stansted, the natural line is north on the A12 to the M11; for Gatwick, south through the river crossings and on to the A2 and M25. Heathrow is the long run west, and the one where traffic on the A13 or the Blackwall approach matters most. Journey times vary with the time of day, so we agree a pickup time that leaves proper margin rather than promising a fixed number of minutes. Every airport pickup includes flight tracking and a meet and greet with a name board in arrivals. See our <a href="/hubs/london-airports/">London airport transfers</a> for the full list of terminals we cover.</p>
<h2>Who books cars in the borough</h2>
<p>Canary Wharf accounts for a steady share of our work: firms moving visitors between offices and hotels, and hotel guests heading out to the airports. Along the riverside at Wapping and Limehouse, residents in the converted wharf buildings book airport runs and evening trips into central London. Across Bow, Bethnal Green, Mile End and Whitechapel, it is mostly families &mdash; a car for a holiday departure with several suitcases, or a late arrival back when the Elizabeth line and DLR have stopped being convenient with children in tow.</p>
<h2>Cruise runs to Southampton</h2>
<p>For a cruise departure, the car collects from your door and loads the luggage once, then heads out to the M25 and round to the M3 for the Southampton terminals. There is no lugging cases onto a train at Whitechapel or Canary Wharf and no transfer between stations. Our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page sets out how the service works; the fare is fixed when you book.</p>
<h2>Canary Wharf office pickups</h2>
<p>We collect from the tower entrances and the estate's drop-off points. Give us the building name and the entrance you will be waiting at, and the driver will meet you there rather than circling. Cars for groups and luggage are available when a team travels together.</p>
<h2>Early flights from City Airport</h2>
<p>City Airport's first departures come early. We agree the pickup time in advance and track the flight, so an on-time departure does not mean an unnecessarily early start. For departures from the other airports, the same principle applies: a fixed fare agreed at booking, whatever the traffic does.</p>
<h2>Groups and luggage</h2>
<p>Larger parties across Bow and Bethnal Green can book a car sized for the group and the cases. Pets are accepted &mdash; tell us when booking. Neighbouring boroughs we also serve include <a href="/cities/hackney/">Hackney</a> and <a href="/cities/newham/">Newham</a>.</p>"""

EN['/cities/bexley/'] = """<h2>Airport transfers from Bexley</h2>
<p>Bexley's position on the A2, with the Dartford Crossing close by, shapes the airport runs. Gatwick is the straightforward one: out to the M25 and round to the south. City Airport sits back in along the A2 and A206 side, a shorter run across south-east London. Heathrow is the long way west, and the one to allow proper margin for. Journey times vary with traffic, so we agree a pickup time rather than quoting a guaranteed duration. Airport pickups include flight tracking and a meet and greet with a name board, and the fare is fixed when you book. Details of the terminals we serve are on our <a href="/hubs/london-airports/">London airport transfers</a> page.</p>
<h2>Cruise runs: Dover and Southampton</h2>
<p>Bexley is well placed for both of the south's main cruise departure points. Dover is straight out on the A2 and M2, the shortest cruise run from the borough. Southampton goes round the M25 to the M3. Either way the car collects from your door, the luggage is loaded once and you are dropped at the terminal. Our <a href="/hubs/cruise-ports/">UK cruise ports</a> page covers the terminals; <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> explains the longer western run in more detail.</p>
<h2>Who books cars in Bexley</h2>
<p>Much of our Bexley work comes from commuters who use the Bexleyheath and Sidcup lines into central London: a car when the trains are disrupted, for a late return, or for a week away with luggage that makes the station walk awkward. Across Welling and Crayford it is mainly families booking airport departures and cruise runs. In Erith, the riverside streets generate a mix of airport trips and journeys out along the A2.</p>
<h2>Dover sailings</h2>
<p>For an early Dover sailing, the pickup time is set backwards from the crossing so you arrive at the terminal with time to spare. The A2 and M2 route avoids central London entirely, which is why the Dover run is the simplest of the cruise journeys from this side of the borough.</p>
<h2>Early flights</h2>
<p>Out-of-hours departures from Gatwick and Heathrow are common. We agree the fare in advance and track your flight on the return, so a delayed landing does not leave you waiting without a car.</p>
<h2>Group luggage</h2>
<p>Cars for groups and luggage are available for larger parties across Bexleyheath, Sidcup and Welling. Pets are accepted &mdash; mention it when you book. We also serve neighbouring <a href="/cities/lewisham/">Lewisham</a>.</p>"""

EN['/cities/lewisham/'] = """<h2>Airport transfers from Lewisham</h2>
<p>Lewisham sits at a useful junction of routes out of south-east London. For Gatwick, the car goes south on the A21 to the M25, or across to the A23 and M23. City Airport is the close one, reached via the A2 and A200 side. Heathrow is the cross-town run west, and the one where traffic on the A2 or the river crossings dictates the day. Journey times vary, so we agree a pickup time with margin rather than promising exact durations. Airport pickups come with flight tracking and a meet and greet with a name board, and the fare is fixed at booking. Our <a href="/hubs/london-airports/">London airport transfers</a> page lists the airports and terminals we cover.</p>
<h2>Who books cars in Lewisham</h2>
<p>Blackheath and Forest Hill families book airport departures and cruise runs, often with several suitcases and children. In New Cross and Deptford, students and creatives book cars for late nights, moving between flats, and trips to the airports when the trains have finished. Catford commuters use us when the Southeastern or Thameslink service is disrupted, or for early starts that the first train cannot make comfortably.</p>
<h2>Cruise runs</h2>
<p>Southampton is the run round the M25 and on to the M3; Dover goes out on the A2 and M2. Either way it is one car door to the terminal, with the luggage loaded once and no changes at stations. The <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page covers the western route; Dover sailings are set from your crossing time.</p>
<h2>Early flights</h2>
<p>Gatwick's early departures are the usual reason for a pre-dawn pickup in the borough. We agree the time and the fare in advance, track the flight on the return, and meet you in arrivals with a name board.</p>
<h2>DLR or car with luggage</h2>
<p>The DLR terminates at Lewisham and the trains are fine for a light journey. With several cases, a pushchair or a group, a pre-booked licensed private hire car from your door is the simpler option &mdash; no changing at Canary Wharf with luggage. Cars for groups and luggage are available.</p>
<h2>Pets</h2>
<p>Pets are accepted in our cars. Tell us when you book so the driver arrives prepared. We also serve neighbouring <a href="/cities/southwark/">Southwark</a> and <a href="/cities/bexley/">Bexley</a>.</p>"""

EN['/cities/barking-dagenham/'] = """<h2>Airport transfers from Barking and Dagenham</h2>
<p>The A13 and A12 do most of the work for airport runs from this side of London. Stansted is north on the A12 to the M11. City Airport is back in along the A13, the shortest of the airport journeys. Southend sits east on the A127 and A13 side. Gatwick goes south round the M25 at Dartford, and Heathrow is the long run west. Journey times vary with traffic, so we agree a pickup time with proper margin rather than quoting a guaranteed duration. Airport pickups include flight tracking and a meet and greet with a name board, and the fare is fixed when you book. See our <a href="/hubs/london-airports/">London airport transfers</a> page for the terminals we serve.</p>
<h2>Who books cars in the borough</h2>
<p>Families across Becontree and Dagenham book airport departures and cruise runs, often with a full set of suitcases. The riverside apartments at Barking generate a steady flow of trips into central London and out to the airports. A large share of our work here comes from early-shift and late-shift workers who need a fixed pickup time they can rely on &mdash; the first train is either too early to walk to or not running at all.</p>
<h2>Cruise runs</h2>
<p>Southampton goes round the M25 to the M3; Dover heads out on the A13 and the M2 side. In both cases the car collects from your door and the luggage is loaded once, with no station changes in between. Our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page covers the western route, and <a href="/hubs/cruise-ports/">UK cruise ports</a> lists the terminals.</p>
<h2>Fixed fares for early pickups</h2>
<p>For a 4am start, the fare is agreed when you book and does not change with the traffic. The driver arrives at the time agreed, and on airport pickups we track the flight so a delayed landing is covered.</p>
<h2>Group luggage</h2>
<p>Cars for groups and luggage are available across Barking, Dagenham and Chadwell Heath &mdash; useful when a family travels together or a shift group shares a run.</p>
<h2>Pets</h2>
<p>Pets are accepted. Mention it when booking so the driver knows to expect them. We also serve neighbouring <a href="/cities/newham/">Newham</a>.</p>"""

EN['/london-station-transfers-kings-cross-euston-to-southampton-heathrow/'] = """<h2>Why arrivals from the north pre-book this run</h2>
<p>Euston is the Avanti West Coast terminus, with long-distance trains arriving from Birmingham, Manchester, Liverpool, Glasgow and Edinburgh. Kings Cross is the LNER East Coast terminus, serving Leeds, York, Newcastle and Edinburgh. Both sit on Euston Road, with St Pancras International between them. Travellers who step off a long train with cases and children in tow know that the taxi rank can involve a wait and a queue in the open air. Pre-booking removes that uncertainty: your driver meets you inside the station with a name board, and the exact meeting point is confirmed by message, so you know precisely where to walk. The train is tracked, so a delay does not mean a lost car. This is a licensed private hire booking with a fixed fare agreed when you book, so a late arrival or a heavier traffic day does not change the price.</p>
<h2>Kings Cross and Euston to Heathrow</h2>
<p>Heathrow lies to the west of London, on the M4 side. In general terms, a car from either terminus heads west across London to the airport. On a quieter road the run is straightforward, but times vary with traffic, so we do not promise a journey time &mdash; we do promise a fixed fare agreed when you book. If you are flying out, allow sensible margin before check-in; if you are flying home, the flight is tracked on airport pickups. For broader coverage of arrivals by rail, see <a href="/stations/">London station transfers</a>; for the two specific termini, <a href="/stations/kings-cross/">Kings Cross station transfers</a> and <a href="/stations/euston/">Euston station transfers</a>. For the wider picture of door-to-door journeys across the city's airports, see <a href="/hubs/london-airports/">London airport transfers</a>.</p>
<h2>Kings Cross and Euston to a Southampton cruise</h2>
<p>Southampton is reached from London via the M3 and then the M27. A single car door-to-terminal beats a second train any day: no hauling cases through another booking hall, no waiting on a platform, no finding a taxi at the far end. Southampton has five cruise terminals spread across the Eastern and Western Docks, and it is worth confirming which one your ship uses before you travel &mdash; see <a href="/southampton-cruise-terminal-postcodes.html">Southampton cruise terminal postcodes</a> for the reference list. The full service is set out on our <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> page, and if you are flying in rather than arriving by rail, there is a dedicated guide to <a href="/heathrow-to-southampton-cruise-terminal.html">Heathrow to Southampton cruise terminal</a> journeys.</p>
<h2>Choosing the car</h2>
<ul>
<li>Saloon: a couple with a normal amount of luggage.</li>
<li>Estate or larger saloon: extra cases, longer cruises.</li>
<li>People carrier: groups, families, heavy luggage.</li>
<li>Pets accepted &mdash; tell us when you book so the right car is sent.</li>
</ul>
<p>All cars are pre-booked, licensed private hire, with a driver who knows the terminals and the drop-off arrangements.</p>
<h3>Can the car wait if the train is delayed?</h3>
<p>Yes. The train is tracked, so the driver knows when you are due in and can adjust. You are met inside the station with a name board, and the exact meeting point is confirmed by message.</p>
<h3>Can two households share one car from different termini?</h3>
<p>Yes. Kings Cross and Euston are only minutes apart on Euston Road, so the driver can collect at one station and then the other before heading to Heathrow or Southampton. Tell us both train times when you book and we will plan the pickup sequence.</p>
<h3>How early should we leave for an embarkation slot?</h3>
<p>Plan backwards from the ship's boarding window, then add margin for traffic on the M3 and the approach roads into the docks. We will not promise a journey time, but we will agree a pickup time with you at booking that gives comfortable clearance.</p>"""

undo = open('/root/px/wfcenrich1229.jsonl', 'w') if APPLY else None
done = skipped = missing = 0
for path, html in EN.items():
    p = os.path.join(ROOT, path.strip('/'), 'index.html')
    if not os.path.isfile(p):
        print('MISSING', path)
        missing += 1
        continue
    s = open(p, encoding='utf-8').read()
    if 'wfcenrich1229' in s:
        skipped += 1
        continue
    block = ('<section id="wfcenrich1229"><div class="wrap" '
             'style="max-width:1000px;margin:0 auto;padding:10px 20px 30px">'
             + html + '</div></section>')
    if '</main>' in s:
        s = s.replace('</main>', block + '</main>', 1)
    elif '<footer' in s:
        i = s.find('<footer')
        s = s[:i] + block + s[i:]
    else:
        print('NO ANCHOR', path)
        missing += 1
        continue
    done += 1
    if APPLY:
        undo.write(json.dumps({'path': p}) + '\n')
        open(p, 'w', encoding='utf-8').write(s)
if undo:
    undo.close()
print(('APPLIED' if APPLY else 'DRY RUN') +
      f' | enriched: {done} | skipped(already): {skipped} | missing: {missing} | total targets: {len(EN)}')
