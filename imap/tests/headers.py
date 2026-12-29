# headers.py <file of headers_test.sur> <folder with address.json, date.json …>: compares them
import json,sys,calendar,collections
rows=json.load(open(sys.argv[1])); want={k:json.load(open(f'{sys.argv[2]}/{k}.json')) for k in ('address','date','id','unstructured','content_type')}
at=collections.Counter(); C=collections.Counter()
for r in rows:
    k=r['kind']; w=want[k][at[k]]; at[k]+=1; assert w['header']==r['header']; e=w['expected']; got=r['parts']
    if k=='address':
        e2=[]
        for a in e or []:
            for m in ([a['mailbox']] if 'mailbox' in a else a['group'].get('addresses') or a['group'].get('mailboxes') or []): e2.append(f"{m.get('name') or ''}|{m.get('address') or ''}")
        e=e2
    elif k=='date':
        if e: e=[str(calendar.timegm((e['year'],e['month'],e['day'],e['hour'],e['minute'],e['second']))-(e['tz_hour']*60+e['tz_minute'])*(-1 if e['tz_before_gmt'] else 1)*60)]
        else: e=['']
    elif k=='id': e=e or []
    elif k=='unstructured': e=[e or '']
    else:
        a=dict((x[0],x[1]) for x in (e or {}).get('attributes') or []); e=[a.get('name',''),a.get('filename','')]; got=[x.split('=',1)[1] for x in got[-2:]]
    C[k,e==got]+=1
    if e!=got: print(k,repr(r['header'])[:200],'\n   want',e,'\n   got ',got)
print(C)
