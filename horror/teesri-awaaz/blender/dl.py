import json,subprocess,glob
T='/root/.claude/projects/-home-user-auto-videos/77c47dc1-fc51-52d6-92d6-c174544badc1/tool-results/'
G={}
def walk(o):
    if isinstance(o,dict):
        if 'generation_id' in o: G.setdefault(o['generation_id'],{}).update({k:v for k,v in o.items() if v})
        for v in o.values(): walk(v)
    elif isinstance(o,list): [walk(v) for v in o]
import re
for l in open('/root/.claude/projects/-home-user-auto-videos/77c47dc1-fc51-52d6-92d6-c174544badc1.jsonl'):
    if 'generation_links' in l and 'download_url' in l:
        c=json.loads(l).get('message',{}).get('content')
        for x in (c if isinstance(c,list) else []):
            y=x.get('content'); y=y if isinstance(y,str) else ''.join(z.get('text','') for z in y or [] if isinstance(z,dict))
            i=y.find('{')
            if i>=0:
                try: walk(json.JSONDecoder().raw_decode(y[i:])[0])
                except Exception as e: print('x',e)
for f in glob.glob(T+'*.txt'):
    s=open(f).read()
    if 'generation_links' not in s[:400]: continue
    s=s; d,_=json.JSONDecoder().raw_decode(s[s.index('{'):]); walk(d)
K=dict(zip("2B1 2B2 2A1 2B3 2C1 3A1 3C1 3A2 3C2 3A3 4Z1 4A1 4K1 4Z2 5A1 5B1 5B2 5A2 6C1 6C2 6K1 6N1 6Y1 knock creak ring".split(),"mIu0NtRtkIw4iO8gKbSq x2D7tqYbpK7eQxmgKhpc JiEhpuMhNAckIfhUDdTN Fe2dq6BzbFsPW7A7mTcf 4gdFzxFVhKIqIRJF35pD ckoT2Pp48rbJiKeTh385 o12aL2ALckwYNwHZIC1i 2SZkF73Y04KIyoFEqkf3 nvfRDpppYoYsDOzcpKU6 a3hpLnkPz0jNwdfS5gYu T6uRgv4fnOOPOqy3nxED PoL7ilUsO1l8bLtdrXFm kZ1p4baXOdm95O0gFi29 ompcJj4yBE63dazDVtKb hW6k1FFBHkMQuGehoIWo hKySNrJdEteSIjNYzIEP n1szR4UbtdyyZWUEur03 pabIn0a40lPQ6nnL3l1S 8KUwFyt9Liu0QIXCncby y7nDG8st2jxSfntuMTVm WQGXbqgVm2V9A1PbNrzN YlthAlmmynTDsHM5AgWq NspsG30MT8VpLdWr6UM8 6rXLQblBqgMMm6cb5MDW IGn17j5YiZfekBl4eDIL kNdTWOWk824lZ7H5Jmem".split()))
W=json.load(open('words1.json')); print(W['1K1'][:3]); print({k:(str(v)[:80]) for k,v in G[K['2B1']].items()})
for k,g in K.items():
    o=G[g]; subprocess.run(['curl','-sSf','-o',f'raw/{k}.mp3',o['download_url']],check=True)
    w=o.get('words')
    if w:
        q=[];sk=False
        for x in w:
            t=x['text'].strip()
            if t.startswith('['): sk=True
            if t and not sk: q.append(x)
            if t.endswith(']'): sk=False
        w=q; W[k]=w if isinstance(w[0],list) else [[x.get('text',x.get('word')),x.get('start',x.get('start_time')),x.get('end',x.get('end_time'))] for x in w if (x.get('text',x.get('word')) or '').strip() and not (x.get('text',x.get('word')) or '').startswith('[')]
json.dump(W,open('words.json','w'),ensure_ascii=False)
for k in K: d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'raw/{k}.mp3'],capture_output=True,text=True).stdout.strip(); print(k,d,W.get(k))
