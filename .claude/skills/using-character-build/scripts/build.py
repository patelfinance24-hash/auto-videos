"""Build one character from a cast file, save it ready to animate, and render approval pictures.
  python build.py <cast.py> <name> [--out chars] [--size 720x960] [--spp 24] [--shots face,full,smile,fear] [--no-render]
Writes <out>/<name>.blend and <out>/<name>_<shot>.png"""
import sys,os,time,argparse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
A=argparse.ArgumentParser(); A.add_argument('cast'); A.add_argument('name'); A.add_argument('--out',default='chars'); A.add_argument('--size',default='720x960'); A.add_argument('--spp',type=int,default=24); A.add_argument('--shots',default='face,full'); A.add_argument('--no-render',action='store_true'); a=A.parse_args()
import human; from human import *
t0=time.time(); OUT=os.path.abspath(a.out); os.makedirs(OUT,exist_ok=True); ns={'__name__':'cast'}; exec(compile(open(a.cast).read(),a.cast,'exec'),ns)
h=ns[a.name](); assert h is not None,'the cast function must end with: return h'
assert h.name==a.name,f'human() was given the name {h.name!r}; it must match the function name {a.name!r}'
tidy_clothes(h); bpy.context.view_layer.update(); print(a.name,'built',round(time.time()-t0,1),'s',flush=True)
for o in list(h.parts.values()): # simulated sheets (shawl, saree end) get bone weights so they follow the body
    if o and o.get('sim'): bind(h,o,('lowerarm','wrist','finger','metacarpal')+(() if o['sim']==2 else ('upperarm',)))
bpy.context.view_layer.update()
for m in bpy.data.materials: m.name=a.name+'.'+m.name
for o in SC.objects:
    if not o.name.startswith(a.name): o.name=a.name+'.'+o.name
h.b['role']='body'; h.rig['role']='rig'
f=f'{OUT}/{a.name}.blend'; bpy.ops.wm.save_as_mainfile(filepath=f,compress=False); print('saved',f,flush=True)
if a.no_render: sys.exit()
W,H_=map(int,a.size.split('x')); c=head_info(h)[1]; c=V((0,c.y-.03,c.z-.12)); K0={k.name:k.value for k in h.b.data.shape_keys.key_blocks}
FACES=dict(smile=dict(mouthSmile=.7,cheekSquint=.4,eyeSquint=.25,browInnerUp=.1),fear=dict(browInnerUp=1,eyeWide=1,jawOpen=.55,mouthStretch=.5,mouthFrown=.35),anger=dict(browDown=.9,noseSneer=.6,eyeSquint=.4,mouthFrown=.4,jawOpen=.12,mouthStretch=.3),sad=dict(browInnerUp=.9,mouthFrown=.7,eyeSquint=.25,eyeLookDown=.3))
area(c+V((-.75,-.85,.35)),c,11,.35,(1,.84,.70)); area(c+V((.75,.55,.35)),c,14,.4,(.6,.74,1)); area(c+V((.6,-1.2,0)),c,4,1,(.8,.88,1)); L=[o for o in SC.objects if o.type=='LIGHT']
SC.world=bpy.data.worlds.new('w'); SC.world.use_nodes=True; b=SC.world.node_tree.nodes['Background']; b.inputs[0].default_value=(.10,.11,.13,1); b.inputs[1].default_value=.35
for s in a.shots.split(','):
    for k in h.b.data.shape_keys.key_blocks:
        if k.name in K0 and k.value!=K0[k.name]: keys(h,**{k.name:K0[k.name]})
    full=s=='full'
    if s in FACES: keys(h,**FACES[s])
    for o in L: o.data.energy*=2.6 if full else 1
    camera(V((.5,-4.6,h.nz*.62)),V((0,0,h.nz*.56)),84,11) if full else camera(c+V((.15,-1.03,.02)),c+V((0,0,-.05)),75,9); SC.camera.data.sensor_fit='VERTICAL'; SC.camera.data.sensor_height=36
    render(f'{OUT}/{a.name}_{s}.png',W,H_,a.spp,.4); print('picture',s,round(time.time()-t0,1),flush=True)
    for o in L: o.data.energy/=2.6 if full else 1
