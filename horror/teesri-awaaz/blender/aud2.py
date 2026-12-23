import sys,os,json; import numpy as np
from aud import rd,norm,pitch,verb,env,SR
os.makedirs('vox',exist_ok=True); E={};U={}
for k in [f[:-4] for f in sorted(os.listdir('raw')) if f[0].isdigit()]:
    x=rd(f'raw/{k}.mp3'); e=env(x,960); E[k]=[round(float(v),3) for v in e/e.max()]
    y=norm(x)
    if k[1]=='C': a=pitch(y,-2.5); a=np.pad(a,(0,max(0,len(y)-len(a))))[:len(y)]; y=verb(y*.8+a*.5,2.2,.9,2600)*.9
    elif k[1]=='B': y=verb(y,.7,.14)
    elif k[1]!='N': y=verb(y,.8,.10)
    y.astype(np.float32).tofile(f'vox/{k}.f32'); U[k]=len(x)/SR
json.dump(E,open('env.json','w')); print(U)
