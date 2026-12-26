# WFC 61-page rewrite data, written by hand (Dec 2026).
# slug: (miles, min_lo, min_hi, route, pickup, train, [(q, a), (q, a)])
# Heathrow = M25 J14/J15 and M4 J4. Gatwick = M23 J9 (North and South terminals).
R = {}
def r(slug, miles, lo, hi, route, pickup, train, faqs):
    R[slug] = dict(miles=miles, lo=lo, hi=hi, route=route, pickup=pickup, train=train, faqs=faqs)

r('alton-to-heathrow-taxi', 40, 55, 80,
  "From Alton the driver joins the A31 east towards Farnham, then the A331 Blackwater Valley Road up to the M3 at Junction 4. The M3 runs north-east to the M25 at Junction 12, and a short clockwise hop to Junction 14 brings you into Terminal 4 or along the A3113 to Terminal 5; Terminals 2 and 3 are reached via Junction 15 and the M4 spur.",
  "We collect anywhere in the GU34 area: Alton town centre, Holybourne, Four Marks, Medstead, Bentworth and Chawton. Alton station on Paper Mill Lane is a handy meeting point if you are arriving by train.",
  "The train from Alton needs a change at Woking and then the RailAir coach to Heathrow, which takes close to two hours with waits. A car is quicker door to door and costs less than several rail tickets for two or more people.",
  [("Which way does the driver go from Alton to Heathrow?", "Usually the A31 and A331 to the M3, then the M25 clockwise to Junction 14 for Terminals 4 and 5, or Junction 15 for Terminals 2 and 3. If the M3 is closed the driver can use the A3 via Guildford instead."),
   ("Do you pick up from villages around Alton?", "Yes. Four Marks, Medstead, Holybourne, Bentworth, Chawton and the rest of GU34 are all covered at a fixed fare.")])

r('andover-to-heathrow-taxi', 52, 60, 85,
  "Andover sits on the A303. The driver takes the A303 east to the M3 at Junction 8, follows the M3 to the M25 at Junction 12 and runs clockwise to Junction 14 for Terminals 4 and 5, or on to Junction 15 for Terminals 2 and 3.",
  "We cover SP10 and SP11: Andover town centre, Charlton, Weyhill, Enham Alamein, Ludgershall and Thruxton. Military families at Tidworth and Middle Wallop can also be collected.",
  "By rail you change at Basingstoke and Reading for the Elizabeth line or the RailAir coach, around two hours in all. The car is direct and simpler with luggage.",
  [("How long is the drive from Andover to Heathrow?", "About an hour in clear traffic and up to 85 minutes at peak times. The A303 and M3 are usually free-flowing before 7am."),
   ("Can you collect from Tidworth or Middle Wallop?", "Yes. Both are within our Andover area and can be booked at a fixed fare.")])

r('barnet-to-gatwick-taxi', 45, 65, 100,
  "From Barnet the driver joins the M25 at Junction 23 (South Mimms) and follows it anticlockwise past Heathrow to Junction 7, then the M23 south to Junction 9 for Gatwick. The orbital route avoids central London and is usually quicker than going through the city.",
  "We collect across EN4 and EN5: High Barnet, New Barnet, East Barnet, Arkley, Cockfosters and Hadley Wood. High Barnet Underground station is an easy meeting point.",
  "The train means the Northern line or Thameslink into the city and the Thameslink or Gatwick Express south, well over 90 minutes with changes. A car avoids lugging cases through King's Cross or London Bridge.",
  [("Does the driver go through central London from Barnet?", "Usually not. The M25 anticlockwise is normally quicker and more reliable than crossing the city, though the driver may choose the A1 and city route late at night if the M25 is closed."),
   ("How early should I leave Barnet for a Gatwick flight?", "The M25 between Junctions 16 and 10 can be slow, so allow up to 100 minutes on weekdays and add two hours at the airport for check-in.")])

r('basingstoke-to-heathrow-taxi', 33, 40, 65,
  "Basingstoke has a fast run to Heathrow: the M3 from Junction 6 north-east to the M25 at Junction 12, then clockwise to Junction 14 for Terminals 4 and 5 or Junction 15 for Terminals 2 and 3.",
  "We collect across RG21 to RG24: the town centre, Chineham, Brighton Hill, Hatch Warren, Kempshott, Old Basing and the business parks off the Ringway.",
  "Rail goes via Reading and the RailAir coach or Elizabeth line, about 75 minutes with a change. The car is quicker for most addresses and easier with luggage.",
  [("Is the M3 the only route from Basingstoke?", "It is by far the quickest. If the M3 is closed the driver can use the A33 to the M4 at Reading and come into Heathrow from the west."),
   ("Do you collect from the Basingstoke business parks?", "Yes, including Chineham Park and the offices around the Ringway. Corporate accounts can be set up on request.")])

r('beaconsfield-to-heathrow-taxi', 15, 20, 35,
  "Beaconsfield is close to Heathrow. The driver joins the M40 at Junction 2, heads east to the M25 at Junction 16, then south to Junction 15 for Terminals 2 and 3 or Junction 14 for Terminals 4 and 5.",
  "We cover HP9: Beaconsfield old and new towns, Seer Green, Jordans, Knotty Green and Wooburn Green. Beaconsfield station on Station Road works well as a meeting point.",
  "There is no direct train; you would go into London Marylebone or change at High Wycombe, which takes far longer than the 25-minute drive.",
  [("How long does Beaconsfield to Heathrow take?", "Around 20 to 25 minutes off-peak, and up to 35 minutes when the M25 between Junctions 16 and 15 is busy."),
   ("Do you pick up from Seer Green and Jordans?", "Yes, all of HP9 and the nearby villages are covered at a fixed fare.")])

r('bedford-to-heathrow-taxi', 60, 70, 100,
  "From Bedford the driver takes the A421 to the M1 at Junction 13, then the M1 south to the M25 at Junction 21 and the M25 anticlockwise to Junction 15 for Terminals 2 and 3, or Junction 14 for Terminals 4 and 5.",
  "We collect across MK40 to MK45: Bedford town centre, Kempston, Brickhill, Putnoe, Biddenham, Wootton and Clapham.",
  "Thameslink to St Pancras and then the Elizabeth line or Piccadilly line takes around two hours. A car is direct and avoids crossing London with luggage.",
  [("Which motorway does the driver use from Bedford?", "The A421 to the M1, then the M25 anticlockwise. When the M25 is slow between Junctions 21 and 16, the driver may use the A41 or M1 and A406 instead."),
   ("Can you collect from Kempston and Wootton?", "Yes, Kempston, Wootton and all the villages around Bedford are covered.")])

r('bedfordshire-to-heathrow-taxi', 50, 60, 100,
  "Most Bedfordshire journeys reach the M1, either at Junction 13 for Bedford and the north of the county or Junctions 10 and 11 for Luton and Dunstable. The driver then follows the M1 south to the M25 at Junction 21 and runs anticlockwise to Heathrow.",
  "We cover the whole county: Bedford, Luton, Dunstable, Leighton Buzzard, Biggleswade, Sandy, Ampthill, Flitwick and the villages between them.",
  "Rail from Bedfordshire runs on Thameslink into St Pancras, then across London to Heathrow, usually around two hours. A car saves the changes and the walk across the station.",
  [("Do you cover all of Bedfordshire?", "Yes, from Leighton Buzzard to Biggleswade and Sandy. The fare is fixed for your exact address."),
   ("How long does it take from Bedfordshire to Heathrow?", "Allow about an hour from the south of the county and up to 100 minutes from the north at peak times.")])

r('bexhill-to-heathrow-taxi', 85, 110, 150,
  "From Bexhill the driver heads north on the A269 and A21 towards Tonbridge, joins the M25 at Junction 5 and runs anticlockwise round the south of London to Junction 14 or 15. An alternative is the A22 and M23 to the M25 at Junction 7, chosen when the A21 is slow.",
  "We collect across TN39 and TN40: Bexhill town centre, Little Common, Cooden, Sidley and Pebsham, plus nearby Hastings and St Leonards.",
  "The train from Bexhill needs changes at Hastings or Brighton and then Gatwick or London, well over three hours to Heathrow. A car is the only sensible door-to-door option.",
  [("How long is Bexhill to Heathrow by car?", "About two hours in good traffic, and up to two and a half hours at peak times. We set your pickup time from your flight time."),
   ("Do you collect from Cooden and Little Common?", "Yes, all of TN39 and TN40 are covered at a fixed fare.")])

r('bracknell-to-gatwick-taxi', 40, 50, 75,
  "From Bracknell the driver takes the A322 to the M3 at Junction 3, then the M3 to the M25 at Junction 12 and the M25 clockwise to Junction 7, then the M23 to Gatwick. On quiet roads the A30 and A322 via Bagshot is a similar alternative.",
  "We cover RG12 and RG42: Bracknell town centre, Binfield, Warfield, Crowthorne, Sandhurst and Ascot. Bracknell station is next to the Lexicon if you prefer to meet in town.",
  "Rail from Bracknell goes via Reading and the North Downs line, or via Waterloo and Victoria, at least two hours. The car is much faster.",
  [("Which junction of the M25 does the driver use for Gatwick?", "Junction 7, where the M23 branches south. From there it is about ten minutes to Junction 9 and the terminals."),
   ("Do you cover Crowthorne and Sandhurst?", "Yes, both are part of our Bracknell area.")])

r('brighton-to-gatwick-taxi', 28, 30, 50,
  "Brighton to Gatwick is a straight run: the A23 north out of the city past Pyecombe, which becomes the M23 at Handcross, then on to Junction 9 for the South and North terminals.",
  "We collect across BN1 to BN3 and the surrounding area: central Brighton, Kemptown, Hove, Preston Park, Patcham, Withdean, Rottingdean and Saltdean.",
  "The train from Brighton to Gatwick is quick at around 30 minutes, but you still need to reach Brighton station. For families, early flights and heavy luggage, a car from the door is easier.",
  [("Is it quicker to take the train or a taxi from Brighton to Gatwick?", "The train is quick if you live near the station. From Hove, Rottingdean or Patcham, the car is usually faster door to door and better with luggage."),
   ("Do you collect from Hove and Rottingdean?", "Yes, all of Brighton and Hove, and the coastal villages, are covered at a fixed fare.")])

r('brighton-to-heathrow-taxi', 70, 85, 120,
  "From Brighton the driver takes the A23 and M23 north to the M25 at Junction 7, then the M25 clockwise to Junction 14 for Terminals 4 and 5, or Junction 15 for Terminals 2 and 3.",
  "We collect from central Brighton, Hove, Kemptown, Preston Park, Patcham, Woodingdean, Rottingdean and Saltdean.",
  "Rail means a train to Gatwick or London and then another train or coach, around two and a half hours. The car is direct.",
  [("How long is Brighton to Heathrow?", "About 85 minutes in clear traffic. Allow up to two hours on weekday mornings because of the M25 between Junctions 8 and 12."),
   ("Can I book a return from Heathrow to Brighton?", "Yes. Give us your flight number and the driver will meet you in arrivals with a name board.")])

r('bromley-to-heathrow-taxi', 30, 60, 100,
  "From Bromley there are two main routes. The driver either heads west on the A232 and A205 South Circular to the A4 and M4, or south to the M25 at Junction 6 and clockwise to Junction 15. The choice depends on traffic on the day.",
  "We collect across BR1 to BR7: Bromley town centre, Beckenham, Chislehurst, Orpington, Petts Wood, Hayes and West Wickham.",
  "By public transport you would go into central London and then out on the Elizabeth line or Piccadilly line, about 100 minutes. A car avoids the changes.",
  [("Which route does the driver take from Bromley to Heathrow?", "The South Circular and M4 in quiet traffic, or the M25 round the south of London when the South Circular is slow. The driver checks live traffic before setting off."),
   ("How long should I allow in rush hour?", "Up to 100 minutes on weekday mornings. Outside the peaks it is usually around an hour.")])

r('chelmsford-to-heathrow-taxi', 65, 75, 110,
  "From Chelmsford the driver takes the A12 south-west to the M25 at Junction 28, then the M25 anticlockwise past the M11 and M1 to Junction 15 for Terminals 2 and 3, or Junction 14 for Terminals 4 and 5.",
  "We collect across CM1 and CM2: Chelmsford city centre, Springfield, Great Baddow, Broomfield, Writtle and Galleywood.",
  "Rail means Greater Anglia to Liverpool Street and then the Elizabeth line across to Heathrow, around 100 minutes. The car is often faster and simpler with luggage.",
  [("How long does Chelmsford to Heathrow take?", "About 75 minutes in clear traffic, and up to 110 minutes when the north side of the M25 is busy."),
   ("Is the Elizabeth line a good alternative from Chelmsford?", "It works if you travel light. With luggage or children, one car from door to terminal is easier.")])

r('chesham-to-gatwick-taxi', 55, 70, 105,
  "From Chesham the driver heads to the A41 or via Amersham to the M25 at Junction 18, then the M25 anticlockwise past Heathrow to Junction 7 and the M23 south to Gatwick.",
  "We collect in HP5 and nearby: Chesham town centre, Chesham Bois, Botley, Ley Hill and Amersham.",
  "The Metropolitan line and rail to Gatwick via central London takes around two and a half hours. A car is much quicker.",
  [("Which way does the driver go from Chesham to Gatwick?", "On the M25 anticlockwise from Junction 18 round the west of London to Junction 7, then the M23."),
   ("Do you also collect from Amersham?", "Yes, Amersham and the villages around Chesham are covered.")])

r('croydon-to-heathrow-taxi', 22, 45, 80,
  "From Croydon the driver usually takes the A232 west through Sutton and Cheam to the A240 and A3, then the M25 at Junction 10 clockwise to Junction 14 or 15. When the M25 is busy the A205 and A316 through Kingston and Twickenham is the alternative.",
  "We collect across CR0 and nearby: central Croydon, East Croydon station, Addiscombe, Shirley, Purley, Coulsdon, Thornton Heath and South Norwood.",
  "By public transport the trip goes via Clapham Junction and central London, around 90 minutes. A car is quicker and easier with luggage.",
  [("How long does Croydon to Heathrow take?", "About 45 minutes in quiet traffic and up to 80 minutes on weekday mornings."),
   ("Do you collect from East Croydon station?", "Yes. Tell us which exit you will use and the driver will meet you there.")])

r('dorking-to-gatwick-taxi', 13, 20, 35,
  "Dorking is close to Gatwick. The driver takes the A24 south and the A264 or Reigate Road towards the M23, or the A25 east to Reigate and the A217 down to the airport, depending on traffic.",
  "We cover RH4 and RH5: Dorking town centre, Westcott, Brockham, Betchworth, Capel, Mickleham and Holmwood.",
  "There is no direct train; you would change at Redhill or Horsham. The 25-minute drive is much simpler.",
  [("How long is Dorking to Gatwick?", "About 20 to 25 minutes, and up to 35 minutes at peak times."),
   ("Do you collect from Mickleham and Brockham?", "Yes, all the villages around Dorking are covered.")])

r('dorking-to-heathrow-taxi', 28, 40, 65,
  "From Dorking the driver heads north on the A24 to Leatherhead and joins the M25 at Junction 9, then runs clockwise to Junction 14 for Terminals 4 and 5, or Junction 15 for Terminals 2 and 3.",
  "We collect across RH4 and RH5: Dorking, Westcott, Brockham, Betchworth, Mickleham, Holmwood and Capel.",
  "Rail goes via Woking and the RailAir coach or via central London, at least 90 minutes. The car is more direct.",
  [("Which M25 junction does the driver use from Dorking?", "Junction 9 at Leatherhead, then clockwise to Junction 14 or 15."),
   ("How long should I allow from Dorking?", "About 40 minutes in clear traffic and up to 65 minutes at peak times.")])

r('dunstable-to-gatwick-taxi', 70, 85, 125,
  "From Dunstable the driver joins the M1 at Junction 11a, follows it south to the M25 at Junction 21, then the M25 anticlockwise past Heathrow to Junction 7 and the M23 to Gatwick.",
  "We collect across LU5 and LU6: Dunstable town centre, Houghton Regis, Caddington, Toddington and Kensworth.",
  "Rail goes via Luton and Thameslink straight through London to Gatwick, around two hours. The car is quicker and avoids carrying luggage.",
  [("How long does Dunstable to Gatwick take?", "About 85 minutes in clear traffic and up to two hours when the western M25 is busy."),
   ("Is there a direct train from Dunstable?", "No. You would first go to Luton station for the Thameslink service to Gatwick.")])

r('ealing-to-gatwick-taxi', 35, 55, 85,
  "From Ealing the driver takes the A406 North Circular and A205 South Circular round to the A3, then the M25 at Junction 10 and clockwise to Junction 7 for the M23. An alternative is to head west to the M25 at Junction 15 and go clockwise round from there.",
  "We cover W5 and W13: Ealing Broadway, Ealing Common, West Ealing, Hanger Hill, Pitshanger and South Ealing.",
  "By train you would go to Victoria or Clapham Junction for the Gatwick Express or Southern, around 75 minutes. A car is easier for families.",
  [("How long is Ealing to Gatwick?", "About an hour in quiet traffic, and up to 85 minutes on weekday mornings."),
   ("Do you pick up at Ealing Broadway station?", "Yes. Tell us which exit and the driver will meet you there.")])

r('ealing-to-heathrow-taxi', 8, 20, 35,
  "Ealing is very close to Heathrow. The driver takes the A4020 Uxbridge Road or the A406 to the A4 and M4, then the M4 spur to Terminals 2 and 3, or the A4 and Bath Road round to Terminals 4 and 5.",
  "We collect across W5 and W13: Ealing Broadway, Ealing Common, West Ealing, Northfields, Hanwell and Pitshanger.",
  "The Elizabeth line from Ealing Broadway reaches Heathrow in about 20 minutes. A car is easier with luggage or children, and on very early flights.",
  [("How long is the drive from Ealing to Heathrow?", "Around 20 minutes off-peak and up to 35 minutes in rush hour."),
   ("Should I take the Elizabeth line or a taxi from Ealing?", "The Elizabeth line is quick if you travel light. With cases or before the first train, a car is easier.")])

r('east-london-to-gatwick-taxi', 45, 65, 110,
  "From east London the driver takes the A13 or A12 to the Blackwall Tunnel or the M25 at Junction 30 via the Dartford Crossing, then the M25 clockwise to Junction 7 and the M23 to Gatwick. Through central London via the A2 and A23 is used when the motorways are slow.",
  "We collect across E postcodes: Stratford, Canary Wharf, Leyton, Walthamstow, Ilford, Barking, East Ham and Docklands.",
  "By rail you would take the Jubilee or Elizabeth line to London Bridge or Farringdon for Thameslink, around 75 minutes. A car is easier with luggage.",
  [("Does the driver use the Dartford Crossing or the Blackwall Tunnel?", "It depends on traffic. The Dartford charge and any tunnel charges are included in your fixed fare."),
   ("How long should I allow from Canary Wharf to Gatwick?", "About 65 minutes in quiet traffic, and up to 110 minutes at peak times.")])

r('eastbourne-to-heathrow-taxi', 85, 110, 150,
  "From Eastbourne the driver heads north on the A22 to East Grinstead and the M25 at Junction 6, or via the A22 and A264 to the M23. The M25 then runs clockwise to Junction 14 or 15.",
  "We collect across BN20 to BN23: Eastbourne town centre, Meads, Old Town, Hampden Park, Langney, Sovereign Harbour, Willingdon and Polegate.",
  "By rail you change at Gatwick or London, well over three hours to Heathrow. A car is the only direct way.",
  [("How long is Eastbourne to Heathrow?", "About two hours in good traffic, up to two and a half hours at peak times."),
   ("Do you collect from Sovereign Harbour?", "Yes, as well as Polegate, Willingdon and the rest of Eastbourne.")])

r('eastleigh-to-gatwick-taxi', 75, 85, 120,
  "From Eastleigh the driver joins the M3 at Junction 13, follows it north-east to the M25 at Junction 12, then the M25 clockwise to Junction 7 and the M23 to Gatwick. The A27 and A23 along the coast is a slower alternative.",
  "We cover SO50 and SO53: Eastleigh town centre, Chandler's Ford, Bishopstoke, Fair Oak and Hedge End, plus Southampton Airport Parkway.",
  "The train from Eastleigh to Gatwick needs changes and takes over two and a half hours. The car is much quicker.",
  [("How long does Eastleigh to Gatwick take?", "About 85 minutes in clear traffic and up to two hours at peak times."),
   ("Can you collect from Southampton Airport Parkway?", "Yes, the station is next to Eastleigh and is easy to reach.")])

r('fareham-to-heathrow-taxi', 72, 80, 110,
  "From Fareham the driver takes the M27 east or west to the M3 via Junction 4, then the M3 north-east to the M25 at Junction 12 and clockwise to Junction 14 or 15. The A3(M) and A3 via Guildford is an alternative.",
  "We collect across PO14 to PO17: Fareham town centre, Portchester, Titchfield, Stubbington, Locks Heath and Wickham.",
  "By rail you change at Southampton or Woking and then catch the RailAir coach, around two and a half hours. A car is direct.",
  [("Which route does the driver take from Fareham?", "Usually the M27 and M3 to the M25. If the M3 is slow, the A3 via Guildford is used."),
   ("Do you collect from Titchfield and Stubbington?", "Yes, all of the Fareham area is covered.")])

r('gillingham-to-heathrow-taxi', 60, 75, 110,
  "From Gillingham the driver joins the M2 at Junction 4, follows it west onto the A2 to the M25 at Junction 2, then the M25 clockwise round the south of London to Junction 14 or 15. When the south side is slow, the Dartford Crossing and north side is used.",
  "We collect across ME7 and ME8: Gillingham town centre, Rainham, Hempstead, Twydall and Wigmore, plus Chatham.",
  "By rail you go to London and then out on the Elizabeth line, around two hours. A car is simpler.",
  [("How long is Gillingham to Heathrow?", "About 75 minutes in clear traffic and up to 110 minutes at peak times."),
   ("Do you collect from Rainham and Chatham?", "Yes, both are covered at a fixed fare.")])

r('grays-to-heathrow-taxi', 40, 55, 95,
  "From Grays the driver joins the M25 at Junction 30 and follows it anticlockwise round the north of London to Junction 15. The A13 into London and the A4 is used when the M25 is slow.",
  "We collect across RM16 and RM17: Grays town centre, Chafford Hundred, South Ockendon, Stifford Clays, Tilbury and Lakeside.",
  "By train you go into London Fenchurch Street and then out on the Elizabeth line, about 100 minutes. A car is quicker.",
  [("How long is Grays to Heathrow?", "About 55 minutes in clear traffic and up to 95 minutes when the M25 is busy."),
   ("Do you collect from Lakeside and Chafford Hundred?", "Yes, both are covered.")])

r('greenwich-to-heathrow-taxi', 22, 50, 90,
  "From Greenwich the driver takes the A2 and A205 South Circular or crosses the river via the Blackwall Tunnel and the A406, then the A4 and M4 to Heathrow. The route depends on traffic on the day.",
  "We collect across SE10 and SE3: Greenwich, Blackheath, Charlton, North Greenwich and the O2, and the Greenwich Peninsula.",
  "By public transport you would take the Jubilee or DLR and then the Elizabeth line, around 75 minutes. A car is easier with luggage.",
  [("How long does Greenwich to Heathrow take?", "About 50 minutes in quiet traffic and up to 90 minutes at peak times."),
   ("Can you collect from the O2?", "Yes. We can collect from the O2, North Greenwich or any address in SE10.")])

r('hailsham-to-heathrow-taxi', 80, 105, 145,
  "From Hailsham the driver takes the A22 north to East Grinstead and the M25 at Junction 6, then clockwise to Junction 14 or 15. The A22, A264 and M23 to Junction 7 is an alternative.",
  "We collect across BN27: Hailsham town centre, Hellingly, Herstmonceux, Lower Dicker and Polegate.",
  "There is no railway station in Hailsham; you would need Polegate and then two changes. A car is far easier.",
  [("How long is Hailsham to Heathrow?", "About 105 minutes in good traffic, up to two and a half hours at peak times."),
   ("Do you collect from Herstmonceux?", "Yes, Herstmonceux and the villages around Hailsham are covered.")])

r('harrow-to-heathrow-taxi', 11, 25, 45,
  "From Harrow the driver heads south on the A312 or A4127 to the A40, then the A437 or A312 into Heathrow via Hayes and the A4. The M25 is rarely needed.",
  "We collect across HA1 to HA3: Harrow on the Hill, Harrow Weald, Wealdstone, Kenton, Pinner and Rayners Lane.",
  "By public transport you go via Rayners Lane on the Piccadilly line, about an hour. A car is quicker and easier with luggage.",
  [("How long is Harrow to Heathrow?", "About 25 minutes off-peak and up to 45 minutes in rush hour."),
   ("Do you pick up from Harrow on the Hill station?", "Yes, the driver can meet you there.")])

r('hatfield-to-heathrow-taxi', 35, 45, 75,
  "From Hatfield the driver joins the A1(M) at Junction 3 or 4, follows it south to the M25 at Junction 23, then the M25 anticlockwise to Junction 15 or 14.",
  "We cover AL9 and AL10: Hatfield town centre, Old Hatfield, the University of Hertfordshire campuses, Welham Green and Brookmans Park.",
  "By rail you take Thameslink or Great Northern into London and then the Elizabeth line, about 90 minutes. A car is more direct.",
  [("How long is Hatfield to Heathrow?", "About 45 minutes in clear traffic and up to 75 minutes at peak times."),
   ("Do you collect from the University of Hertfordshire?", "Yes, from both College Lane and de Havilland campuses.")])

r('heathrow-to-ascot-taxi', 12, 20, 35,
  "From Heathrow the driver takes the M25 south to Junction 13, then the A30 and A329 or A332 through Windsor Great Park to Ascot. The A30 via Egham and Virginia Water is the usual route.",
  "We drop off anywhere in SL5: Ascot, Sunninghill, Sunningdale, South Ascot, Cheapside and the racecourse.",
  "By train from Heathrow you change at Reading or Feltham, around an hour. The car takes about 25 minutes.",
  [("Can you drop off at Ascot Racecourse?", "Yes. On race days the driver will use the designated drop-off points, so allow extra time."),
   ("How long is Heathrow to Ascot?", "About 20 to 25 minutes, and up to 35 minutes on race days or at peak times.")])

r('heathrow-to-excel-london-taxi', 25, 50, 90,
  "From Heathrow the driver takes the M4 and A4 into London, then the A406 North Circular or the A13 to ExCeL in Custom House. The route through the city via the Embankment and the Limehouse Link is used late at night.",
  "We drop off at the ExCeL entrance you need, usually the East or West entrance, and at nearby hotels such as the Aloft, Novotel and Sunborn.",
  "The Elizabeth line runs from Heathrow to Custom House for ExCeL in about 55 minutes. A car is better with heavy exhibition kit or a group.",
  [("Which ExCeL entrance do you drop off at?", "Tell us your hall and we will use the nearest entrance, usually East or West."),
   ("How long is Heathrow to ExCeL?", "About 50 minutes off-peak and up to 90 minutes in rush hour.")])

r('heathrow-to-liverpool-transfer', 200, 210, 270,
  "From Heathrow the driver takes the M25 to the M40, then the M42, M6 and M62 or M56 into Liverpool. The journey is long, so we plan a comfort stop at a motorway services.",
  "We drop off across Liverpool: the city centre, the Albert Dock, Liverpool Lime Street, the cruise terminal, Anfield, Allerton and the Wirral.",
  "By rail you go into London Euston for the train to Liverpool Lime Street, around three hours. A car is more comfortable with luggage.",
  [("How long is Heathrow to Liverpool?", "About three and a half hours, and up to four and a half hours with traffic and a comfort stop."),
   ("Can you drop off at the Liverpool cruise terminal?", "Yes. We know the access points and timings at the terminal.")])

r('heathrow-to-olympia-london-taxi', 13, 30, 55,
  "From Heathrow the driver takes the M4 east onto the A4, then turns off at Hammersmith or Earls Court to reach Olympia on Hammersmith Road.",
  "We drop off at the Olympia entrance you need, usually Hammersmith Road, and at nearby hotels in Kensington and Hammersmith.",
  "The Piccadilly line takes about 50 minutes to Earls Court, then a short walk. A car is quicker with luggage or exhibition kit.",
  [("Which Olympia entrance do you use?", "Usually the Hammersmith Road entrance. Tell us your hall and we will choose the best spot."),
   ("How long is Heathrow to Olympia?", "About 30 minutes off-peak and up to 55 minutes in rush hour.")])

r('heathrow-to-stratford-upon-avon-transfer', 95, 100, 140,
  "From Heathrow the driver takes the M25 to the M40 at Junction 16, follows the M40 north to Junction 15 at Warwick, then the A46 into Stratford-upon-Avon.",
  "We drop off anywhere in Stratford-upon-Avon: the town centre, the Royal Shakespeare Theatre, the hotels along the river, and nearby villages such as Welford and Alveston.",
  "By train you go via London Marylebone, around three hours. A car is much quicker.",
  [("How long is Heathrow to Stratford-upon-Avon?", "About 100 minutes in clear traffic and up to two hours and twenty minutes at peak times."),
   ("Can you drop off at the Royal Shakespeare Theatre?", "Yes, at the main entrance on Waterside.")])

r('heathrow-to-twickenham-stadium-taxi', 7, 15, 30,
  "Twickenham Stadium is close to Heathrow. The driver takes the A30 or A312 to the A316 and Chertsey Road and onto Rugby Road. On match days road closures apply, so drop-off is at the nearest open point.",
  "We drop off at the stadium, the Lensbury and the hotels in Twickenham, Richmond and Teddington.",
  "By public transport you change at Hounslow or Feltham and walk from Twickenham station, around 45 minutes. A car is quicker.",
  [("What happens on match days?", "The roads around the stadium close, so the driver drops you at the nearest open point. Allow extra time."),
   ("How long is Heathrow to Twickenham Stadium?", "About 15 minutes off-peak and up to 30 minutes at busy times.")])

r('heathrow-to-wembley-stadium-taxi', 13, 25, 50,
  "From Heathrow the driver takes the A312 or the M4 to the A406 North Circular, then the A406 to Wembley and the stadium on Engineers Way.",
  "We drop off at Wembley Stadium, Wembley Arena and the hotels at Wembley Park.",
  "By public transport you change from the Piccadilly line to the Jubilee or Metropolitan line, about an hour. A car is quicker.",
  [("What happens on event days?", "The roads around Wembley are busy and some close, so the driver drops you at the nearest open point."),
   ("How long is Heathrow to Wembley Stadium?", "About 25 minutes off-peak and up to 50 minutes in rush hour or on event days.")])

r('hemel-hempstead-to-heathrow-taxi', 28, 35, 60,
  "From Hemel Hempstead the driver joins the M1 at Junction 8 or the M25 at Junction 20 via the A41, then the M25 anticlockwise to Junction 15 or 14.",
  "We collect across HP1 to HP3: Hemel Hempstead town centre, Leverstock Green, Adeyfield, Boxmoor, Apsley, Bovingdon and Kings Langley.",
  "By rail you go into London Euston and then across to Heathrow, around 90 minutes. A car is quicker.",
  [("How long is Hemel Hempstead to Heathrow?", "About 35 minutes in clear traffic and up to an hour at peak times."),
   ("Do you collect from Kings Langley and Bovingdon?", "Yes, both are covered.")])

r('hertford-to-heathrow-taxi', 45, 55, 90,
  "From Hertford the driver takes the A414 to the A1(M) or the A10 to the M25, then the M25 anticlockwise to Junction 15 or 14.",
  "We collect across SG13 and SG14: Hertford town centre, Bengeo, Hertingfordbury, Ware and Hertford Heath.",
  "By rail you go into London and then the Elizabeth line, around two hours. The car is more direct.",
  [("How long is Hertford to Heathrow?", "About 55 minutes in clear traffic and up to 90 minutes when the M25 is busy."),
   ("Do you collect from Ware?", "Yes, Ware is covered at a fixed fare.")])

r('high-wycombe-to-heathrow-taxi', 22, 30, 50,
  "From High Wycombe the driver joins the M40 at Junction 3 or 4, heads east to the M25 at Junction 16, then south to Junction 15 or 14.",
  "We collect across HP10 to HP15: High Wycombe town centre, Hazlemere, Downley, Booker, Loudwater, Marlow and Princes Risborough.",
  "By train you go via London Marylebone and the Elizabeth line, around 90 minutes. A car is much quicker.",
  [("How long is High Wycombe to Heathrow?", "About 30 minutes off-peak and up to 50 minutes in rush hour."),
   ("Do you collect from Marlow?", "Yes, Marlow and the villages around High Wycombe are covered.")])

r('hounslow-to-heathrow-taxi', 4, 10, 20,
  "Hounslow is next to Heathrow. The driver takes the A30 Great South West Road or the A4 Bath Road straight into the terminals.",
  "We collect across TW3 to TW5: Hounslow town centre, Hounslow West, Isleworth, Cranford, Heston and Lampton.",
  "The Piccadilly line from Hounslow reaches Heathrow in about 15 minutes. A car is easier with luggage and before the first train.",
  [("How long is Hounslow to Heathrow?", "About 10 to 15 minutes, and up to 20 minutes in rush hour."),
   ("Is it worth booking a car for such a short trip?", "Yes, if you have luggage, children or an early flight. The fare is fixed.")])

r('kingston-to-gatwick-taxi', 25, 40, 65,
  "From Kingston the driver takes the A3 south to the M25 at Junction 10, then the M25 clockwise to Junction 7 and the M23 to Gatwick. The A240 and A217 via Reigate is an alternative.",
  "We collect across KT1 and KT2: Kingston town centre, Norbiton, Surbiton, New Malden, Ham and Kingston Hill.",
  "By rail you change at Clapham Junction, around an hour. A car is quicker.",
  [("How long is Kingston to Gatwick?", "About 40 minutes in clear traffic and up to 65 minutes at peak times."),
   ("Do you collect from Surbiton?", "Yes, Surbiton and New Malden are covered.")])

r('london-to-gatwick-taxi', 30, 60, 100,
  "From central London the driver takes the A23 south through Brixton and Streatham to the M23, or the A3 and M25 from the west. The route depends on your address and traffic on the day.",
  "We collect from any address in London: the West End, the City, Canary Wharf, the hotels around Hyde Park and Kensington, and all the main stations.",
  "The Gatwick Express from Victoria takes about 30 minutes, but you still need to get to the station. A car from your door is easier with luggage.",
  [("How long is London to Gatwick?", "About an hour from central London, and up to 100 minutes in rush hour."),
   ("Do you collect from hotels?", "Yes, from any hotel in London. Tell us the hotel name and the driver will meet you in reception.")])

r('luton-to-gatwick-taxi', 70, 80, 120,
  "From Luton the driver joins the M1 at Junction 10, follows it south to the M25 at Junction 21, then the M25 anticlockwise past Heathrow to Junction 7 and the M23 to Gatwick.",
  "We collect across LU1 to LU4: Luton town centre, Luton Airport, Stopsley, Leagrave, Wigmore and Barton-le-Clay.",
  "Thameslink runs from Luton to Gatwick directly in about 100 minutes. A car is quicker with luggage.",
  [("Can you collect from Luton Airport?", "Yes, from the arrivals hall at Luton Airport, with a name board."),
   ("How long is Luton to Gatwick?", "About 80 minutes in clear traffic and up to two hours at peak times.")])

r('luton-to-heathrow-taxi', 35, 40, 70,
  "From Luton the driver joins the M1 at Junction 10, follows it south to the M25 at Junction 21, then the M25 anticlockwise to Junction 15 or 14.",
  "We collect across LU1 to LU4: Luton town centre, Luton Airport, Stopsley, Leagrave, Wigmore and Caddington.",
  "By rail you go into London and then out to Heathrow, about 90 minutes. A car is quicker.",
  [("Can you collect from Luton Airport for a Heathrow connection?", "Yes, from the arrivals hall at Luton Airport, with a name board."),
   ("How long is Luton to Heathrow?", "About 40 minutes in clear traffic and up to 70 minutes at peak times.")])

r('maidenhead-to-gatwick-taxi', 45, 55, 85,
  "From Maidenhead the driver joins the M4 at Junction 8/9, heads east to the M25 at Junction 15, then clockwise to Junction 7 and the M23 to Gatwick.",
  "We collect across SL6: Maidenhead town centre, Cookham, Bray, Furze Platt, Holyport and Taplow.",
  "The Elizabeth line and train via central London takes around two hours. A car is quicker.",
  [("How long is Maidenhead to Gatwick?", "About 55 minutes in clear traffic and up to 85 minutes when the M25 is busy."),
   ("Do you collect from Cookham and Bray?", "Yes, both are covered.")])

r('newbury-to-gatwick-taxi', 75, 85, 120,
  "From Newbury the driver joins the M4 at Junction 13, heads east to the M25 at Junction 15, then clockwise to Junction 7 and the M23 to Gatwick. The A34 and M3 is an alternative.",
  "We collect across RG14 and RG20: Newbury town centre, Thatcham, Greenham, Hungerford and the villages around them.",
  "By rail you change at Reading and take the North Downs line to Gatwick, around two hours. A car is quicker.",
  [("How long is Newbury to Gatwick?", "About 85 minutes in clear traffic and up to two hours at peak times."),
   ("Do you collect from Thatcham and Hungerford?", "Yes, both are covered.")])

r('north-london-to-gatwick-taxi', 40, 65, 110,
  "From north London the driver usually takes the M25 anticlockwise from Junction 23 or 25 round the west of London to Junction 7 and the M23. Through central London on the A23 is used when the M25 is slow or late at night.",
  "We collect across N postcodes: Islington, Camden, Highgate, Finchley, Muswell Hill, Enfield, Tottenham and Wood Green.",
  "Thameslink runs from Finsbury Park, Kentish Town and St Pancras to Gatwick, around an hour. A car is easier with luggage.",
  [("Does the driver go via the M25 or through London?", "It depends on traffic. The driver checks live traffic before setting off."),
   ("How long is north London to Gatwick?", "About 65 minutes in clear traffic and up to 110 minutes at peak times.")])

r('oxfordshire-to-gatwick-taxi', 90, 100, 140,
  "From Oxfordshire the driver takes the M40 to the M25 at Junction 16, then the M25 anticlockwise past Heathrow to Junction 7 and the M23 to Gatwick. From the south of the county, the A34 and M4 is used instead.",
  "We collect across Oxfordshire: Oxford, Abingdon, Didcot, Wantage, Witney, Bicester, Banbury, Thame and Henley.",
  "By rail you change at Reading for the North Downs line, around two hours. A car is direct.",
  [("Do you collect from anywhere in Oxfordshire?", "Yes, from Banbury to Henley. The fare is fixed for your exact address."),
   ("How long is Oxford to Gatwick?", "About 100 minutes in clear traffic and up to two hours and twenty minutes at peak times.")])

r('redhill-to-gatwick-taxi', 8, 15, 25,
  "Redhill is close to Gatwick. The driver takes the A23 south through Salfords and Horley straight to the airport.",
  "We collect across RH1: Redhill town centre, Merstham, Earlswood, Salfords and Reigate.",
  "The train from Redhill to Gatwick takes about ten minutes. A car is easier with luggage and before the first train.",
  [("How long is Redhill to Gatwick?", "About 15 minutes, and up to 25 minutes in rush hour."),
   ("Do you collect from Reigate?", "Yes, Reigate is covered.")])

r('redhill-to-heathrow-taxi', 30, 40, 70,
  "From Redhill the driver joins the M23 at Junction 8, then the M25 at Junction 7, heading clockwise to Junction 14 or 15.",
  "We collect across RH1 and RH2: Redhill, Reigate, Merstham, Earlswood and Salfords.",
  "By rail you change at Gatwick or Woking and then the RailAir coach, around 90 minutes. A car is quicker.",
  [("How long is Redhill to Heathrow?", "About 40 minutes in clear traffic and up to 70 minutes at peak times."),
   ("Do you collect from Reigate?", "Yes, Reigate is covered.")])

r('richmond-to-gatwick-taxi', 30, 50, 75,
  "From Richmond the driver takes the A316 and A3 south to the M25 at Junction 10, then clockwise to Junction 7 and the M23 to Gatwick.",
  "We collect across TW9 and TW10: Richmond town centre, Kew, Petersham, Ham and East Sheen.",
  "By rail you change at Clapham Junction, around an hour. A car is easier with luggage.",
  [("How long is Richmond to Gatwick?", "About 50 minutes in clear traffic and up to 75 minutes at peak times."),
   ("Do you collect from Kew?", "Yes, Kew is covered.")])

r('sittingbourne-to-heathrow-taxi', 70, 85, 120,
  "From Sittingbourne the driver joins the M2 at Junction 5, heads west onto the A2 to the M25 at Junction 2, then clockwise round the south of London to Junction 14 or 15.",
  "We collect across ME9 and ME10: Sittingbourne town centre, Milton Regis, Kemsley, Borden and Iwade.",
  "By rail you go into London and then the Elizabeth line, around two hours. A car is direct.",
  [("How long is Sittingbourne to Heathrow?", "About 85 minutes in clear traffic and up to two hours at peak times."),
   ("Do you collect from Iwade and Borden?", "Yes, both are covered.")])

r('slough-to-heathrow-taxi', 8, 15, 25,
  "Slough is next to Heathrow. The driver takes the A4 Bath Road east or the M4 to Junction 4 and straight into the terminals.",
  "We collect across SL1 to SL3: Slough town centre, Langley, Cippenham, Burnham, Britwell and Colnbrook.",
  "The Elizabeth line from Slough to Heathrow takes about 20 minutes with a change. A car is easier with luggage.",
  [("How long is Slough to Heathrow?", "About 15 minutes, and up to 25 minutes in rush hour."),
   ("Do you collect from Langley?", "Yes, Langley and the rest of Slough are covered.")])

r('surrey-to-gatwick-taxi', 25, 30, 75,
  "Most of Surrey reaches Gatwick via the M25 to Junction 7 and the M23. From the south and east of the county, the A23, A24 and A264 are more direct.",
  "We collect across Surrey: Guildford, Woking, Epsom, Leatherhead, Reigate, Dorking, Farnham, Camberley and Esher.",
  "Rail from Surrey to Gatwick often needs a change at Redhill or Clapham Junction. A car is direct.",
  [("Do you collect from anywhere in Surrey?", "Yes, from Farnham to Oxted. The fare is fixed for your exact address."),
   ("How long is Surrey to Gatwick?", "From 20 minutes for towns near the airport to about 75 minutes from the west of the county at peak times.")])

r('thame-to-gatwick-taxi', 75, 90, 130,
  "From Thame the driver joins the M40 at Junction 7 or 8, heads east to the M25 at Junction 16, then the M25 anticlockwise past Heathrow to Junction 7 and the M23 to Gatwick.",
  "We collect across OX9: Thame town centre, Haddenham, Long Crendon and Chinnor.",
  "By rail you go via Haddenham and London Marylebone, around two and a half hours. A car is direct.",
  [("How long is Thame to Gatwick?", "About 90 minutes in clear traffic and up to two hours and ten minutes at peak times."),
   ("Do you collect from Haddenham?", "Yes, Haddenham and Long Crendon are covered.")])

r('uckfield-to-gatwick-taxi', 20, 30, 45,
  "From Uckfield the driver takes the A22 north to East Grinstead and then the A264 to Crawley and Gatwick, or the A272 and A23.",
  "We collect across TN22: Uckfield town centre, Maresfield, Framfield, Buxted and Nutley.",
  "By rail you change at East Croydon, around 90 minutes. A car is much quicker.",
  [("How long is Uckfield to Gatwick?", "About 30 minutes in clear traffic and up to 45 minutes at peak times."),
   ("Do you collect from Buxted and Maresfield?", "Yes, both are covered.")])

r('west-london-to-heathrow-taxi', 10, 20, 50,
  "From west London the driver takes the A4 and M4 to the M4 spur for Terminals 2 and 3, or the A4 Bath Road round to Terminals 4 and 5. The A40 and A312 is used from the north-west.",
  "We collect across W postcodes: Chiswick, Hammersmith, Fulham, Kensington, Shepherd's Bush, Acton and Ealing.",
  "The Elizabeth line and Piccadilly line run from west London to Heathrow. A car is easier with luggage.",
  [("How long is west London to Heathrow?", "About 20 minutes from Ealing or Chiswick, and up to 50 minutes from Kensington in rush hour."),
   ("Do you collect from Kensington hotels?", "Yes, from any hotel in west London.")])

r('weybridge-to-gatwick-taxi', 25, 35, 60,
  "From Weybridge the driver joins the M25 at Junction 11, then clockwise to Junction 7 and the M23 to Gatwick.",
  "We collect across KT13: Weybridge town centre, St George's Hill, Oatlands, Brooklands and Walton-on-Thames.",
  "By rail you change at Clapham Junction or Redhill, around 90 minutes. A car is quicker.",
  [("How long is Weybridge to Gatwick?", "About 35 minutes in clear traffic and up to an hour at peak times."),
   ("Do you collect from St George's Hill?", "Yes, St George's Hill and Oatlands are covered.")])

r('winchester-to-gatwick-taxi', 70, 80, 115,
  "From Winchester the driver joins the M3 at Junction 9 or 10, heads north-east to the M25 at Junction 12, then clockwise to Junction 7 and the M23 to Gatwick.",
  "We collect across SO21 to SO23: Winchester city centre, Kings Worthy, Badger Farm, Twyford, Alresford and Olivers Battery.",
  "By rail you change at Clapham Junction or Woking, around two hours. A car is quicker.",
  [("How long is Winchester to Gatwick?", "About 80 minutes in clear traffic and up to 115 minutes at peak times."),
   ("Do you collect from Alresford?", "Yes, Alresford and the villages around Winchester are covered.")])

r('witney-to-gatwick-taxi', 95, 105, 145,
  "From Witney the driver takes the A40 east to Oxford, then the M40 to the M25 at Junction 16, and the M25 anticlockwise past Heathrow to Junction 7 and the M23 to Gatwick.",
  "We collect across OX28 and OX29: Witney town centre, Ducklington, Carterton, Eynsham and Burford.",
  "By rail you go via Oxford and Reading, around two and a half hours. A car is direct.",
  [("How long is Witney to Gatwick?", "About 105 minutes in clear traffic and up to two and a half hours at peak times."),
   ("Do you collect from Carterton and Burford?", "Yes, both are covered.")])
