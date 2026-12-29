# compare.py <how many> > file: rules at random, with the times that dateutil gives. Needs python-dateutil.
# A time that the clocks skip is left out and not counted (RFC 5545), which dateutil does not do by itself.
import random, sys
from datetime import datetime, timezone
from itertools import islice
from zoneinfo import ZoneInfo
from dateutil.rrule import rrulestr
R = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
Z = ["Europe/Berlin", "America/New_York", "Asia/Jakarta", "Australia/Lord_Howe", "America/Sao_Paulo", "Europe/Dublin", "Africa/Casablanca", "Asia/Kathmandu", "UTC", "Pacific/Apia"]
D = "MO TU WE TH FR SA SU".split()
def some(xs, n=3): return ",".join(map(str, sorted(R.sample(xs, R.randint(1, n)))))
def exists(t, z): return datetime.fromtimestamp(t.replace(tzinfo=z).timestamp(), z).replace(tzinfo=None) == t
n = 0
while n < int(sys.argv[1]):
    f = R.choice(["YEARLY", "MONTHLY", "WEEKLY", "DAILY", "HOURLY", "MINUTELY", "SECONDLY"])
    p = ["FREQ=" + f]
    if R.random() < .5: p.append(f"INTERVAL={R.randint(2, 40 if f in ('HOURLY', 'MINUTELY', 'SECONDLY') else 5)}")
    count = R.randint(1, 30) if R.random() < .5 else None
    if R.random() < .4: p.append("BYMONTH=" + some(range(1, 13)))
    k = R.random()
    if k < .2: p.append("BYMONTHDAY=" + some([*range(1, 32), *range(-31, 0)]))
    elif k < .3 and f in ("YEARLY", "HOURLY", "MINUTELY", "SECONDLY"): p.append("BYYEARDAY=" + some([*range(1, 367), *range(-366, 0)], 6))
    if R.random() < .4:
        if f in ("YEARLY", "MONTHLY") and R.random() < .6: p.append("BYDAY=" + some([f"{i}{d}" for d in D for i in (1, 2, 3, 4, 5, -1, -2)]))
        else: p.append("BYDAY=" + some(D, 5))
    elif f == "YEARLY" and k > .8 and "INTERVAL" not in p[-1] and not any("INTERVAL" in x for x in p): p.append("BYWEEKNO=" + some([*range(1, 54), -1, -2]) + ";BYDAY=" + some(D))
    if R.random() < .25: p.append("BYHOUR=" + some(range(24)))
    if R.random() < .25: p.append("BYMINUTE=" + some(range(60)))
    if R.random() < .15: p.append("BYSECOND=" + some(range(60)))
    # (in a first week, dateutil picks among the days from the start on; the RFC picks from the whole week)
    if R.random() < .3 and len(p) > 1 and f != "WEEKLY" and not any("BYWEEKNO" in x for x in p): p.append("BYSETPOS=" + some([1, 2, 3, -1, -2]))
    if R.random() < .3: p.append("WKST=" + R.choice(D))
    rule = ";".join(p)
    start = datetime(R.randint(1995, 2045), R.randint(1, 12), R.randint(1, 28), R.choice([0, 1, 2, 2, 3, 9, 23]), R.choice([0, 15, 30]), 0)
    zone = R.choice(Z); z = ZoneInfo(zone)
    # (dateutil takes very long for rules that find nothing: only the first 100 years, and few tries)
    try: it = rrulestr(rule, dtstart=start)
    except ValueError: continue
    if f in ("HOURLY", "MINUTELY", "SECONDLY") and any(x.startswith("BY") for x in p):
        if sum(x.startswith("BY") for x in p) > 2: continue
    import signal
    def late(*a): raise TimeoutError
    signal.signal(signal.SIGALRM, late); signal.setitimer(signal.ITIMER_REAL, .1)
    out = []
    try:
        for t in it:
            if exists(t, z): out.append(int(t.replace(tzinfo=z).timestamp()))
            if len(out) >= min(count or 40, 40): break
    except TimeoutError: continue
    finally: signal.setitimer(signal.ITIMER_REAL, 0)
    print(f"{zone}|{start:%Y%m%dT%H%M%S}|{rule}{f';COUNT={count}' if count else ''}|{','.join(map(str, out))}")
    n += 1
