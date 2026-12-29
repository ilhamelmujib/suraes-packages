# mails.py <file of mails_test.sur> <folder>: the same mails in the folder's .json files (Stalwart's mail-parser, resources/eml), compared
import json,sys,os,base64,hashlib,collections,re,calendar
rows=json.load(open(sys.argv[1])); C=collections.Counter(); show=int(sys.argv[3]) if len(sys.argv)>3 else 0
only=sys.argv[4] if len(sys.argv)>4 else None
def sq(s): return ''.join((s or '').split())
def people(vs):
    out=[]
    for v in vs:
        for a in v.get('address') or []:
            for m in ([a['mailbox']] if 'mailbox' in a else a['group'].get('addresses') or a['group'].get('mailboxes') or []): out.append(f"{m.get('name') or ''}|{m.get('address') or ''}")
    return out
for r in rows:
    f=os.path.join(sys.argv[2],r['name'][:-4]+'.json')
    if not os.path.exists(f): C['no answer']+=1; continue
    d=json.load(open(f)); P=d['parts']; H=P[0]['headers']
    get=lambda n:[h['value'] for h in H if h['name'].lower()==n and isinstance(h['value'],dict)]
    want={}
    for k in ('from','to','cc'): want[k]=people(get(k))
    s=get('subject'); want['subject']=(s[0].get('text') or '') if s else ''
    t=[x['date_time'] for x in get('date') if 'date_time' in x]
    if t:
        t=t[0]; off=(t['tz_hour']*60+t['tz_minute'])*(-1 if t['tz_before_gmt'] else 1)
        want['date']=calendar.timegm((t['year'],t['month'],t['day'],t['hour'],t['minute'],t['second']))-off*60
    else: want['date']=None
    top=[p for p in P if p['message']==0]
    want['text']=sq(''.join(p.get('text') or '' for p in top if p['kind']=='text' and 'attachment' not in p['roles']))
    want['html']=sq(''.join(p.get('text') or '' for p in top if p['kind']=='html' and 'attachment' not in p['roles']))
    want['files']=sorted(hashlib.sha256(base64.b64decode(p['binary']) if isinstance(p.get('binary'),str) else b'').hexdigest() for p in top if p['kind'] in('binary','inline_binary'))
    got=dict(r); got['text']=sq(r['text']); got['html']=sq(r['html'])
    got['files']=sorted(x[2] for x in r['files'] if x[1]!='message/rfc822' and not x[1].startswith('text/'))
    want['files']=[x for x in want['files']]
    for k in want:
        ok=want[k]==got.get(k)
        C[k,ok]+=1
        if not ok and (not only or only==k) and show>0: show-=1; print(r['name'],k,'\n   want',str(want[k])[:300],'\n   got ',str(got.get(k))[:300])
for k in sorted(C,key=str): print(k,C[k])
