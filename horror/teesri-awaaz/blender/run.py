# python run.py <part><shot> <w> <h> <spp> <out> <t,..|all> [threads] [fps] [i/n]
import sys,time; from house import *
S_,W,H,SPP,OUT,ts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]; TH=int((sys.argv+['1'])[7]) if len(sys.argv)>7 else 1; FPS=int(sys.argv[8]) if len(sys.argv)>8 else 12; PART=sys.argv[9] if len(sys.argv)>9 else '0/1'
import scenes; P_=S_[0]; a0,b0,fn=scenes.S[S_]; CH=[]
_c=Char
def C(*w):
    r=[_c(x) for x in w]; CH.extend(r); return r if len(r)>1 else r[0]
scenes.C=C; anim=fn(); post=getattr(anim,'post',None)
setup(W,H,SPP,getattr(anim,'exp',.75),TH); night(); fog_all(); c=SC.cycles; c.max_bounces=3; c.diffuse_bounces=getattr(anim,'db',1); c.glossy_bounces=1; c.transparent_max_bounces=8; c.denoising_prefilter='FAST'; c.denoising_quality='HIGH'; c.adaptive_threshold=.02
wide=getattr(anim,'wide',False)
for m_ in bpy.data.materials:
    for q_ in (m_.node_tree.nodes if m_.node_tree else []):
        if q_.type=='BSDF_PRINCIPLED':
            if wide: q_.inputs['Subsurface Weight'].default_value=0
            elif 'skin' in m_.name: q_.subsurface_method='BURLEY'
        if q_.type=='BUMP' and 'skin' in m_.name and not wide: q_.inputs['Strength'].default_value=min(1,q_.inputs['Strength'].default_value*2.4)
print('built',round(time.time()-T0 if 'T0' in globals() else 0,1),flush=True)
os.makedirs(OUT,exist_ok=True)
if ts=='all': L=list(range(round(a0*FPS),round(b0*FPS))); i0,m=map(int,PART.split('/')); L=L[i0*len(L)//m:(i0+1)*len(L)//m]; L=[(i/FPS,f'{OUT}/{i:04d}.png') for i in L]
else: L=[(float(x),f'{OUT}/{S_}_{float(x):05.2f}.png') for x in ts.split(',')]
for t,f in L:
    if os.path.exists(f) and ts=='all': continue
    t1=time.time(); [c.reset() for c in CH]; anim(t); [c.ap(t) for c in CH]
    if post: post(t)
    reface()
    SC.render.filepath=f; bpy.ops.render.render(write_still=True); print(S_,t,round(time.time()-t1,1),flush=True)
