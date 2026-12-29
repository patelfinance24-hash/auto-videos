"""Animate saved characters with a clip file and render the result.
  python animate.py <clip.py> [--chars chars] [--out out] [--t 0.5,2.0] [--size 540x960] [--spp 4] [--fps 12] [--threads N]
--t renders single test pictures. Without it every frame is rendered (finished frames are skipped, so it can be stopped and restarted) and joined into <out>/<clip>.mp4 with the voices.
The clip file sets `duration` and defines `setup(C)` returning `anim(t)`; see examples/clip_example.py."""
import sys,os,time,argparse,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
A=argparse.ArgumentParser(); A.add_argument('clip'); A.add_argument('--chars',default='chars'); A.add_argument('--out',default='out'); A.add_argument('--t'); A.add_argument('--size',default='1080x1920'); A.add_argument('--spp',type=int,default=4); A.add_argument('--fps',type=int,default=12); A.add_argument('--threads',type=int,default=os.cpu_count() or 2); a=A.parse_args()
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import character as ch; from character import *
name=os.path.splitext(os.path.basename(a.clip))[0]; W,H=map(int,a.size.split('x')); CH=[]
CAM=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); SC.camera=CAM
def C(who,**k): c=ch.Char(os.path.join(a.chars,who+'.blend'),**k); CH.append(c); return c
def cam(p,to,lens=60):
    p,to=V(p),V(to); CAM.location=p; CAM.rotation_euler=(to-p).to_track_quat('-Z','Y').to_euler(); d=CAM.data; d.lens=lens; d.sensor_fit='VERTICAL'; d.sensor_height=36
def light(p,to,power,size=.6,col=(1,1,1)):
    d=bpy.data.lights.new('key','AREA'); d.energy=power; d.size=size; d.color=col; o=link(bpy.data.objects.new('key',d)); o.location=p; o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); return o
def studio(at=(0,0),floor=True,k=1):
    """plain neutral stage, only there to show the character"""
    x,y=at; light((x-1.6,y-2.4,2.6),(x,y,1.2),95*k,.8,(1,.86,.72)); light((x+1.7,y+1.6,2.5),(x,y,1.3),110*k,.6,(.62,.76,1)); light((x+1.8,y-2.6,1.4),(x,y,1.1),26*k,1.6,(.85,.92,1))
    if floor:
        m=bpy.data.materials.new('stage'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.10,.105,.115,1); p.inputs['Roughness'].default_value=.85
        me=bpy.data.meshes.new('stage'); me.from_pydata([(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[],[(0,1,2,3)]); o=link(bpy.data.objects.new('stage',me)); me.materials.append(m)
ns=dict(vars(ch),C=C,cam=cam,light=light,studio=studio,__name__='clip'); t0=time.time(); exec(compile(open(a.clip).read(),a.clip,'exec'),ns); dur=ns['duration']; anim=ns['setup'](C)
r=SC.render; r.engine='CYCLES'; c=SC.cycles; c.samples=a.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=2; c.transparent_max_bounces=8; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False
r.resolution_x=W; r.resolution_y=H; r.use_persistent_data=True; r.threads_mode='FIXED'; r.threads=a.threads; r.hair_type='STRIP'; v=SC.view_settings; v.view_transform='AgX'; v.look='AgX - Medium High Contrast'; v.exposure=.5
w=bpy.data.worlds.new('w'); SC.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.045,.052,.065,1); b.inputs[1].default_value=1
for m in bpy.data.materials: # few samples need stronger skin relief and a cheaper skin model
    for q in (m.node_tree.nodes if m.node_tree and 'skin' in m.name else []):
        if q.type=='BSDF_PRINCIPLED': q.subsurface_method='BURLEY'
        if q.type=='BUMP': q.inputs['Strength'].default_value=min(1,q.inputs['Strength'].default_value*2.4)
print('ready',round(time.time()-t0,1),'s',flush=True)
def shot(t,f):
    t1=time.time(); [q.reset() for q in CH]; anim(t); [q.ap(t) for q in CH]; r.filepath=os.path.abspath(f); bpy.ops.render.render(write_still=True); print(f,round(time.time()-t1,1),'s',flush=True)
os.makedirs(a.out,exist_ok=True)
if a.t:
    for x in a.t.split(','): shot(float(x),f'{a.out}/{name}_{float(x):05.2f}.png')
    sys.exit()
D=f'{a.out}/{name}_{W}x{H}_{a.fps}'; os.makedirs(D,exist_ok=True); N=round(dur*a.fps)
for i in range(N):
    f=f'{D}/{i:04d}.png'
    if not os.path.exists(f): shot(i/a.fps,f)
# in-between frames up to 24 a second, then the voices
S=[(p,at) for p,at in ch.AUDIO if p]; cmd=['ffmpeg','-v','error','-y','-framerate',str(a.fps),'-i',f'{D}/%04d.png']
for p,_ in S: cmd+=['-i',p]
vf='null' if a.fps>=24 else 'tpad=stop_mode=clone:stop_duration=0.5,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none'; F=f'[0:v]{vf},format=yuv420p[v]'
if S: F+=''.join(f';[{i+1}:a]aresample=48000,adelay={round(at*1000)}:all=1[a{i}]' for i,(_,at) in enumerate(S))+';'+''.join(f'[a{i}]' for i in range(len(S)))+f'amix=inputs={len(S)}:normalize=0,apad[a]'
subprocess.run(cmd+['-filter_complex',F,'-map','[v]']+(['-map','[a]','-c:a','aac','-b:a','192k'] if S else [])+['-t',str(dur),'-c:v','libx264','-crf','17','-preset','slow','-movflags','+faststart',f'{a.out}/{name}.mp4'],check=True); print('video',f'{a.out}/{name}.mp4')
