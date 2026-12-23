import json,sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor as E
def c(u,o=None):
    r=subprocess.run(['curl','-sS','-f','-m','200','-A','Mozilla/5.0']+(['-o',o] if o else [])+[u],capture_output=True); return r.stdout if r.returncode==0 else sys.stderr.write(u+str(r.stderr)+'\n')
jobs=[]
for a in sys.argv[1:]:
    k,_,res=a.partition(':'); res=res or '1k'; f=json.loads(c('https://api.polyhaven.com/files/'+k)); d=f'a/{k}/'
    if 'gltf' in f:
        g=f['gltf'][res]['gltf']; L=[(g['url'],d+k+'.gltf')]+[(v['url'],d+p) for p,v in g['include'].items()]
    else: L=[(f[m][res]['jpg']['url'],d+m+'.jpg') for m in ('Diffuse','nor_gl','Rough') if m in f]
    for u,o in L: assert '..' not in o; os.makedirs(os.path.dirname(o),exist_ok=True); jobs.append((u,o))
list(E(8).map(lambda j:c(*j),jobs))
