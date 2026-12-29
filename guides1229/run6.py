"""Woodford: parking-safety block on airport-parking-vs-chauffeur.html and
2027 dates block on bank-holiday-airport-transfers.html. Dry run; --apply writes."""
import sys,os,re,tarfile,time
import gen
ROOT='/var/www/woodfordchauffeurcars.co.uk/'
ACC='#d4a259'
rd=lambda f:open(f,encoding='utf-8').read()

def block(mark,body):
    return ('<!--%s--><style>.ny29{max-width:900px;margin:26px auto;padding:6px 16px 12px;'
        'border:2px solid %s;border-radius:12px;line-height:1.6;text-align:left}'
        '.ny29 h2{font-size:22px;margin:12px 0 10px}.ny29 p{margin:0 0 12px}'
        '.ny29 ul{margin:0 0 12px;padding-left:22px}.ny29 li{margin:5px 0}.ny29 .tw{overflow-x:auto}'
        '.ny29 table{width:100%%;border-collapse:collapse;font-size:15px}'
        '.ny29 th,.ny29 td{text-align:left;padding:8px 10px;border-bottom:1px solid rgba(127,127,127,.4);vertical-align:top}'
        '.ny29 th{border-bottom:3px solid %s}.ny29 a{color:inherit;text-decoration:underline}</style>'
        '<div class="ny29">')%(mark,ACC,ACC)+gen.md(body.strip())+'</div>'

A=('airport-parking-vs-chauffeur.html','ps29','Our fares','''
## The safety question: official parking, meet-and-greet or a chauffeur
Price is only half the comparison. The other half is what happens to your car, and to your schedule, while you are away.
|Option|What you hand over|What to check before you book|
|Official on-airport parking|Your car, in a monitored compound|The daily rate grows with every night away, and the shuttle bus carries every case at both ends|
|Off-site meet-and-greet|Your car and your keys, often to a firm you never see again|Consumer investigations have repeatedly found the cheapest operators keeping cars in unsecured fields; confirm the company is genuine, insured and independently reviewed before handing over keys|
|A fixed-fare chauffeur|Nothing: the car stays on your own driveway|Book early enough to get the dawn slots in school holidays|
If a meet-and-greet quote is dramatically cheaper than everyone else's, the discount is being paid for somewhere, usually in where the car spends the fortnight. A chauffeur transfer removes the question entirely: the car never leaves home, the fare is fixed each way, and the return pickup follows the flight you actually land on, not the one printed on the booking two weeks earlier.
''')
B=('bank-holiday-airport-transfers.html','bh29','What you need to know','''
## The 2027 bank holidays, and the two worth planning around
|Date|Day|Holiday in England and Wales|
|1 January|Friday|New Year's Day|
|26 March|Friday|Good Friday|
|29 March|Monday|Easter Monday|
|3 May|Monday|Early May bank holiday|
|31 May|Monday|Spring bank holiday|
|30 August|Monday|Summer bank holiday|
|27 December|Monday|Christmas Day, substitute day|
|28 December|Tuesday|Boxing Day, substitute day|
New Year's Day 2028 falls on a Saturday, so its substitute lands on Monday 3 January 2028, and that quirk makes the end of 2027 unusually stretchable. Two combinations do most of the work: book 22 to 25 March plus 30 March to 2 April and the Easter weekend turns eight days of leave into sixteen away, 20 March to 4 April; book just 29 to 31 December and the substitute days hand you 25 December to 3 January off, ten days for three.
## Why bank holiday travel bites
The whole country travels on the same four days, and the railway saves its biggest engineering jobs for long weekends, so replacement buses and sold-out long-stay parking are the standing pattern. The fix is dull and reliable: fix the car when you book the trip. A fare agreed in January is unchanged in August, the pickup is sized to the real luggage, and a 4am start happens on your schedule, not a holiday timetable's. Travelling as a family? See our [family transfers with fitted child seats](/family-airport-transfers-child-seats.html), and if you are still weighing the car park, start with [parking or a chauffeur](/airport-parking-vs-chauffeur.html).
''')

if __name__=='__main__':
    GO='--apply' in sys.argv;W={};bad=0
    for fn,mark,anchor,body in (A,B):
        f=ROOT+fn;s=rd(f)
        if '<!--%s-->'%mark in s:print('already there',fn);continue
        m=re.search(r'<h2[^>]*>\s*'+re.escape(anchor),s)
        if not m:print('NO ANCHOR',fn,anchor);bad+=1;continue
        i=m.start()
        print('insert %s before %r in %s | ctx: %s'%(mark,anchor,fn,re.sub(r'<[^>]+>|\s+',' ',s[i-80:i])[-40:]))
        W[f]=s[:i]+block(mark,body)+s[i:]
    print('files',len(W),'problems',bad)
    if GO and not bad and W:
        with tarfile.open('/root/backups/b1229/wfc-ps-bh-%d.tgz'%time.time(),'w:gz') as z:
            for f in W:z.add(f)
        for f,h in W.items():open(f,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN')
