# files.py <first year> <last year> <folder>: when the events of its .ics files take place, by recurring-ical-events (needs icalendar too)
import sys,glob,datetime as D
from zoneinfo import ZoneInfo
import icalendar, recurring_ical_events as R
Z=ZoneInfo("Europe/Berlin"); a,b=int(sys.argv[1]),int(sys.argv[2])
def t(x):
    if not isinstance(x,D.datetime): x=D.datetime(x.year,x.month,x.day)
    return int((x if x.tzinfo else x.replace(tzinfo=Z)).timestamp())
for f in sorted(glob.glob(sys.argv[3]+'/**/*.ics',recursive=True)):
    n=f.split('/')[-1]
    try:
        c=icalendar.Calendar.from_ical(open(f,'rb').read())
        l=R.of(c).between(D.datetime(a,1,1,tzinfo=Z),D.datetime(b,1,1,tzinfo=Z))
        o=sorted((t(e.start),t(e.end),str(e.get('SUMMARY',''))) for e in l if str(e.get('STATUS',''))!='CANCELLED')
        print(n+'|'+';'.join(f'{x}-{y}' for x,y,_ in o))
    except Exception as e: print(n+'|error '+type(e).__name__+' '+str(e)[:80].replace('\n',' '))
