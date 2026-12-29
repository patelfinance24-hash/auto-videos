"""Loads a character saved by build.py and moves it with plain functions of time. Used by animate.py.
Every frame: c.reset() -> your moves (they add up) -> c.ap(t), which adds breathing, blinking, lip-sync, hair, and writes the pose.
Angles are degrees about the world axes of the rest pose (x = nod/swing, y = tilt/roll, z = turn), character facing -Y."""
import bpy,json,random,os,numpy as np
from math import sin,cos,pi,radians as rad
from mathutils import Vector as V,Matrix,Euler,noise
SC=bpy.context.scene; AUDIO=[]
def link(o): SC.collection.objects.link(o); return o
def ss(a,b,x):
    """smooth 0->1 between times a and b"""
    x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
def pulse(a,b,c,d,x): return ss(a,b,x)*(1-ss(c,d,x))
def nz(t,s,f=1): return noise.noise(V((t*f,s*7.31,s*1.7)))
VIS={'क':'kk','ख':'kk','ग':'kk','घ':'kk','ह':'aa','च':'CH','छ':'CH','ज':'CH','झ':'CH','ट':'DD','ठ':'DD','ड':'DD','ढ':'DD','ड़':'RR','त':'DD','थ':'TH','द':'DD','ध':'TH','न':'nn','ण':'nn','प':'PP','फ':'FF','ब':'PP','भ':'PP','म':'PP','य':'I','र':'RR','ल':'nn','व':'FF','श':'CH','ष':'CH','स':'SS'}
VOW={'ा':'aa','ि':'I','ी':'I','ु':'U','ू':'U','े':'E','ै':'E','ो':'O','ौ':'O','अ':'aa','आ':'aa','इ':'I','ई':'I','उ':'U','ऊ':'U','ए':'E','ऐ':'E','ओ':'O','औ':'O'}
LAT=[('sh','CH'),('ch','CH'),('th','TH'),('ph','FF'),('oo','U'),('ee','I'),('ou','O'),('ow','O'),('ng','nn'),*[(c,v) for v,cs in dict(PP='bpm',FF='fvw',DD='td',kk='kgcqx',CH='j',SS='sz',nn='nl',RR='r',aa='ah',E='e',I='iy',O='o',U='u').items() for c in cs]]
def latin(w):
    q=[]; i=0; w=w.lower()
    while i<len(w):
        for k,v in LAT:
            if w.startswith(k,i): q.append((v,2.4 if v in('aa','E','I','O','U') else 1.0)); i+=len(k); break
        else: i+=1
    return q
def visemes(words):
    """[[word,start,end],...] -> [(mouth shape,start,end),...]; Devanagari and Latin letters"""
    out=[]
    for w,a,b in words:
        q=latin(w); cs=[c for c in w if c in VIS or c in VOW or c=='्']
        for i,c in enumerate(cs):
            if c in VOW: q.append((VOW[c],2.4))
            elif c in VIS:
                q.append((VIS[c],1.0)); n=cs[i+1] if i+1<len(cs) else None
                if n and n!='्' and n not in VOW: q.append(('aa',1.1))
        T=sum(x for _,x in q) or 1; t=a
        for v,x in q: d=(b-a)*x/T; out.append((v,t,t+d)); t+=d
    return out
HAIRW=1.9
class Char:
    def __init__(s,path,ground_hem=False):
        """path: the .blend written by build.py. ground_hem: stretch a skirt/saree ('lower') down to the floor"""
        who=os.path.splitext(os.path.basename(path))[0]
        with bpy.data.libraries.load(os.path.abspath(path)) as (a,b): b.objects=list(a.objects)
        s.who=who; s.obs=[o for o in b.objects if o]; [link(o) for o in s.obs]; s.rig=next(o for o in s.obs if o.get('role')=='rig'); s.body=next(o for o in s.obs if o.get('role')=='body'); bpy.context.view_layer.update()
        if ground_hem:
            lo=next(o for o in s.obs if o.name.startswith(who+'.lower')); mw=lo.matrix_world; mi=mw.inverted(); z0=min((mw@v.co).z for v in lo.data.vertices)
            for v in lo.data.vertices:
                p=mw@v.co; q=max(0,1-(p.z-z0)/.5); p.z-=(z0-.012)*q*q*(3-2*q); p.y-=.13*q**1.6*max(0,min(1,(.06-p.y)/.10)); p.x*=1+.10*q*q; v.co=mi@p
        s.K={}
        for o in s.obs:
            k=getattr(o.data,'shape_keys',None)
            for q in (k.key_blocks if k else []): s.K.setdefault(q.name,[]).append(q)
        s.base={n:q[0].value for n,q in s.K.items() if n.startswith('viseme') or n[0].islower() and '-' not in n and 'macro' not in n and any(n.startswith(p) for p in('brow','eye','jaw','mouth','cheek','nose','tongue'))}
        s.P0={b.name:b.matrix_basis.to_quaternion() for b in s.rig.pose.bones}; s.bind={b.name:(b.matrix.copy()) for b in s.rig.pose.bones}; s.leg=s.rig.pose.bones['upperleg01.L'].head.z; s.stance=.62; s.toes={d:[b.name for b in s.rig.pose.bones if b.name.startswith('toe') and b.name.endswith('-1.'+d)] for d in 'LR'}
        s.hair=next((o for o in s.obs if o.name.startswith(who+'_hair')),None)
        # strands about one pixel wide: crisp at few samples
        for o in s.obs:
            if o.type=='CURVES':
                c=o.data; bd='beard' in o.name; nc=len(c.curves)
                if not bd: c.remove_curves(indices=[i for i in range(nc) if i%5 in(1,3)])
                a=c.attributes['radius']; r=np.zeros(len(c.points),np.float32); a.data.foreach_get('value',r); a.data.foreach_set('value',r*(HAIRW if not bd else 1.35)); c.update_tag()
        z_=s.rig.data.bones['head'].head_local.z
        if s.hair:
            q=np.zeros(len(s.hair.data.points)*3,np.float32); s.hair.data.attributes['position'].data.foreach_get('vector',q)
        if s.hair and np.percentile(q[2::3],3)<z_-.03: # long hair: the ends follow the chest, not the head
            c=s.hair.data; n=len(c.points); s.H=np.zeros(n*3,np.float32); c.attributes['position'].data.foreach_get('vector',s.H); s.H=np.c_[s.H.reshape(-1,3),np.ones(n)]; z0=s.rig.data.bones['head'].head_local.z; q=np.clip((z0+.03-s.H[:,2])/.20,0,1); s.hw=q*q*(3-2*q); s.hair.parent=None; s.hair.parent=s.rig; s.hair.matrix_parent_inverse=Matrix.Identity(4); s.hair.matrix_basis=Matrix.Identity(4)
        s.lines=[]; s.seed=sum(map(ord,who)); r=random.Random(s.seed); s.bl=[]; t=r.uniform(.6,2)
        while t<40: s.bl.append(t); t+=r.uniform(1.8,4.2)
        s.reset()
    def say(s,line,at):
        """line: a .json made by voice.py; at: second at which the audio starts"""
        d=json.load(open(line)) if isinstance(line,str) else line; s.lines.append((visemes(d['words']),at,d['env'])); AUDIO.append((d.get('audio'),at)); return s
    def place(s,x,y,rz=0,z=0): s.rig.location=(x,y,z); s.rig.rotation_mode='XYZ'; s.rig.rotation_euler=(0,0,rad(rz))
    def reset(s): s.R={}; s.X={}; s.gaze=(0,0); s.blinks=True; s.wind=.004; s.life=1; s.feet={}; s.hands={}; s.armk=1; s.swing={'L':0,'R':0}
    def p(s,b,rx=0,ry=0,rz=0): a=s.R.setdefault(b,[0,0,0]); a[0]+=rx; a[1]+=ry; a[2]+=rz; return s
    def x(s,**k):
        for a,v in k.items(): s.X[a]=s.X.get(a,0)+v
        return s
    def head(s,rx=0,ry=0,rz=0): s.p('neck01',rx*.3,ry*.3,rz*.3); s.p('neck02',rx*.2,ry*.2,rz*.2); s.p('head',rx*.5,ry*.5,rz*.5); return s
    def ap(s,t):
        for d in 'LR': # relaxed fingers unless a move sets them
            if not any(b.startswith('finger') and b.endswith(d) for b in s.R): fist(s,d,13)
        L=s.life; S=s.seed; br=sin(t*2*pi/3.4+S)
        s.p('spine02',-.9*br*L); s.p('spine01',-.5*br*L); s.p('clavicle.L',0,-1.0*br*L); s.p('clavicle.R',0,1.0*br*L)
        s.head(2.0*nz(t,S,.5)*L,1.4*nz(t,S+1,.4)*L,2.4*nz(t,S+2,.45)*L); s.p('spine03',.5*nz(t,S+5,.3)*L,.8*nz(t,S+6,.3)*L,1.0*nz(t,S+7,.3)*L)
        if s.blinks:
            for b in s.bl:
                if -.09<t-b<.20: s.x(eyeBlinkLeft=ss(-.09,0,t-b)*(1-ss(.04,.20,t-b)),eyeBlinkRight=ss(-.09,0,t-b)*(1-ss(.04,.20,t-b)))
        talk=0
        for vs,at,en in s.lines:
            u=t-at; e=0
            if -.1<u<len(en)/50+.2: i=int(max(0,u)*50); e=max(en[max(0,i-2):i+3] or [0]); e=min(1,e*1.5)
            if e<=0.02: continue
            talk=max(talk,e)
            for v,a,b in vs:
                w=ss(a-.055,a+.03,u)*(1-ss(b-.03,b+.055,u))
                if w>0: s.x(**{'viseme_'+v:w*(.95 if v in('PP','FF') else .35+.6*e)})
        if talk: s.x(jawOpen=.10*talk,browInnerUp=.10*talk); s.head(-1.6*talk+1.5*nz(t,S+9,2.2)*talk,0,2*nz(t,S+11,1.4)*talk)
        gx=s.gaze[0]+1.2*round(nz(t,S+20,1.3)*2); gy=s.gaze[1]+.8*round(nz(t,S+21,1.1)*2)
        for e in('eye.L','eye.R'): s.p(e,-gy,0,gx)
        for n,b in s.base.items():
            v=max(0,min(1,b+s.X.get(n,0)+(s.X.get(n[:-4],0) if n.endswith('Left') else s.X.get(n[:-5],0) if n.endswith('Right') else 0)))
            for q in s.K[n]:
                if abs(q.value-v)>1e-4: q.value=v
        for b in s.rig.pose.bones:
            r=s.R.get(b.name); b.rotation_mode='QUATERNION'
            if r: R=Euler([rad(a) for a in r]).to_matrix(); M=b.bone.matrix_local.to_3x3(); b.rotation_quaternion=(M.inverted()@R@M).to_quaternion()@s.P0[b.name]
            else: b.rotation_quaternion=s.P0[b.name]
        bpy.context.view_layer.update()
        if not any(b.startswith(('upperleg','lowerleg','foot')) for b in s.R): # legs not posed by hand: keep the feet planted
            for d in 'LR': s._foot(d,*s.feet.get(d,(0,0,0)))
        for d in 'LR':
            n=[b.name for b in s.rig.pose.bones if b.name.endswith('.'+d) and b.name.startswith(('upperarm','lowerarm','wrist'))]; fk=any(b in s.R for b in n if not b.startswith('wrist')); B=s.rig.pose.bones; q0={b:B[b].rotation_quaternion.copy() for b in n}
            if not fk or s.armk<1: # arms hang relaxed; swing in degrees, + forward
                a=rad(4+s.swing[d]); s._hand(d,s._reach(d,.13,.97*sin(a),-.97*cos(a)),1,(-1,.15,0),(.35,-1,-.2))
            if fk and s.armk<1:
                for b in n: B[b].rotation_quaternion=B[b].rotation_quaternion.slerp(q0[b],s.armk)
                bpy.context.view_layer.update()
            if d in s.hands: s._hand(d,*s.hands[d])
        if hasattr(s,'H'):
            f=lambda b:np.array(s.rig.pose.bones[b].matrix@s.bind[b].inverted())
            A=s.H@f('head').T; C=s.H@f('spine01').T; q=A*(1-s.hw[:,None])+C*s.hw[:,None]; q=q[:,:3]; w=s.wind*s.hw; q[:,0]+=w*(np.sin(t*2.1+q[:,2]*9)+.6*np.sin(t*3.7+q[:,0]*40)); q[:,1]+=w*.7*np.sin(t*2.6+q[:,2]*7+1)
            s.hair.data.attributes['position'].data.foreach_set('vector',q.astype(np.float32).ravel()); s.hair.data.update_tag()
    def _turn(s,b,q,at):
        """rotate a bone and everything after it by q around a point (skeleton space)"""
        pb=s.rig.pose.bones[b]; pb.matrix=Matrix.Translation(at)@q.to_matrix().to_4x4()@Matrix.Translation(-at)@pb.matrix; bpy.context.view_layer.update()
    def _two(s,a,b,e,target,pole):
        """two-bone solve: put the start of bone e on target, joint b bending towards pole"""
        B=s.rig.pose.bones; H,J,E=B[a].head.copy(),B[b].head.copy(),B[e].head.copy(); l1=(J-H).length; l2=(E-J).length; v=target-H; L=max(abs(l1-l2)+.01,min(v.length,(l1+l2)*.998)); n=v.normalized()
        x=(l1*l1-l2*l2+L*L)/(2*L); u=pole-n*pole.dot(n); K=H+n*x+u.normalized()*max(0,l1*l1-x*x)**.5
        s._turn(a,(J-H).rotation_difference(K-H),H); J=B[b].head.copy(); s._turn(b,(B[e].head-J).rotation_difference(H+n*L-J),J)
    def _foot(s,d,fwd,up,pitch):
        """fwd/up: ankle offset from standing, metres. pitch: + heel up (toes stay flat), - toes up"""
        b='foot.'+d; M=s.bind[b]; A=M.translation.copy(); A.x*=s.stance; s._two('upperleg01.'+d,'lowerleg01.'+d,b,A+V((0,-fwd,up)),V((0,-1,0)))
        pb=s.rig.pose.bones[b]; h=pb.head.copy(); pb.matrix=Matrix.Translation(h)@Matrix.Rotation(rad(pitch),4,'X')@M.to_3x3().to_4x4(); bpy.context.view_layer.update()
        if pitch>0:
            for q in s.toes[d]: s._turn(q,Matrix.Rotation(rad(-pitch),3,'X').to_quaternion(),s.rig.pose.bones[q].head.copy())
    def _hand(s,d,target,k,palm,elbow):
        B=s.rig.pose.bones; x=1 if d=='L' else -1; a,b,w='upperarm01.'+d,'lowerarm01.'+d,'wrist.'+d; k=max(0,min(1,k))
        if k<=0: return
        H,J,E=B[a].head.copy(),B[b].head.copy(),B[w].head.copy(); n=(E-H).normalized(); now=(J-H)-n*(J-H).dot(n); want=V((x*elbow[0],-elbow[1],elbow[2])); s._two(a,b,w,E.lerp(target,k),now.normalized()*(1-k)+want.normalized()*k)
        if palm is not None: # roll the forearm and wrist so the palm faces the wanted way
            h=B[w].head.copy(); ax=(h-B[b].head).normalized(); m=(B['finger5-1.'+d].head-h).cross(B['finger2-1.'+d].head-h)*x; g=V((x*palm[0],-palm[1],palm[2])); m-=ax*m.dot(ax); g-=ax*g.dot(ax)
            if m.length>1e-4 and g.length>1e-2:
                from mathutils import Quaternion as Q
                r=m.angle(g)*(1 if ax.dot(m.cross(g))>0 else -1); r=max(-2,min(2,r))*k; s._turn('lowerarm02.'+d,Q(ax,r*.55),B['lowerarm02.'+d].head.copy()); s._turn(w,Q(ax,r*.45),B[w].head.copy())
    def hand_to(s,d,out=0,fwd=.55,up=-.3,k=1,palm=None,elbow=(.5,-.35,-1)):
        """hand d ('L'/'R') to a point measured from its own shoulder in arm lengths: out = away from the body, fwd = in front, up"""
        s.hands[d]=(s._reach(d,out,fwd,up),k,palm,elbow); return s
    def _reach(s,d,out,fwd,up):
        B=s.rig.pose.bones; x=1 if d=='L' else -1; H=B['upperarm01.'+d].bone.head_local; J=B['lowerarm01.'+d].bone.head_local; L=(J-H).length+(B['wrist.'+d].bone.head_local-J).length; return H+V((x*out,-fwd,up))*L
    def hand_at(s,d,point,k=1,palm=None,elbow=(.5,-.35,-1)):
        """hand d to a point in the scene (a prop, a door handle, another person). Call after place()/walk()"""
        s.hands[d]=(s._local(point),k,palm,elbow); return s
    def _local(s,point): return (Matrix.Translation(s.rig.location)@s.rig.rotation_euler.to_matrix().to_4x4()).inverted()@V(point)
    def bone(s,b,tail=True): q=s.rig.pose.bones[b]; return s.rig.matrix_world@(q.tail if tail else q.head)
def fist(c,s,k=38):
    x=1 if s=='L' else -1
    for i in(2,3,4,5):
        for j in(1,2,3): c.p(f'finger{i}-{j}.{s}',0,k*x,0)
def hug(c,k=1,t=0):
    """arms wrapped around the body: cold, scared"""
    q=.8*sin(t*2*pi/3.4); c.armk=k
    if k<=0: return
    for s,a in HUG.items():
        c.p('upperarm01.'+s,*a[:3]); c.p('lowerarm01.'+s,a[3]+q,a[4],a[5]); c.p('lowerarm02.'+s,0,a[6],0); c.p('wrist.'+s,*a[7:]); fist(c,s,14)
HUG=dict(R=[-2.4,9.3,13.3,-36.3,-46.6,68.3,4.0,41.9,-45.8,12.8],L=[9.8,-9.2,-34.4,-32.9,36.8,-40.8,23.9,48.5,26.8,-19.9])

# ---------- ready-made moves: call inside anim(t); they add to each other
MOOD=dict(happy=dict(mouthSmile=.6,cheekSquint=.35,eyeSquint=.2),sad=dict(browInnerUp=.8,mouthFrown=.6,eyeSquint=.2),fear=dict(browInnerUp=.9,eyeWide=.8,jawOpen=.12,mouthStretch=.25),scream=dict(browInnerUp=1,eyeWide=1,jawOpen=.75,mouthStretch=.6,mouthLowerDown=.4),angry=dict(browDown=.85,noseSneer=.45,eyeSquint=.3,mouthFrown=.35),worry=dict(browInnerUp=.6,eyeWide=.15,mouthFrown=.2),suspicious=dict(browDown=.4,eyeSquint=.45,mouthPress=.2))
def mood(c,name,k=1): c.x(**{a:v*k for a,v in MOOD[name].items() if a in c.K or a+'Left' in c.K})
def raise_arm(c,d='R',k=1):
    """open hand held out in front: showing, offering, asking"""
    c.hand_to(d,.05,.62,-.30,k,palm=(-.25,.1,1)); fist(c,d,10*k)
def point(c,d='R',k=1,to=None):
    """point straight ahead, or at a scene point `to`"""
    H=c.rig.pose.bones['upperarm01.'+d].bone.head_local; x=1 if d=='L' else -1; v=(c._local(to)-H).normalized() if to is not None else V((-x*.12,-1,.02)).normalized(); c.hand_to(d,v.x*x*.94,-v.y*.94,v.z*.94,k,palm=(0,0,-1)); c.p('finger1-2.'+d,0,20*x*k,0)
    for i in(3,4,5):
        for j in(1,2,3): c.p(f'finger{i}-{j}.{d}',0,80*x*k,0)
def hand_to_face(c,d='R',k=1):
    """hand over the mouth: shock"""
    B=c.rig.pose.bones; m=B['head'].bone; H=B['upperarm01.'+d].bone.head_local; x=1 if d=='L' else -1; q=B['jaw'].bone.tail_local if 'jaw' in B else m.head_local; c.hands[d]=(V((x*.055,q.y-.05,q.z-.02)),k,(-.35,-1,.1),(.9,.1,-1)); fist(c,d,18*k)
def nod(c,t,at,n=2,deg=9): 
    if at<t<at+n*.45: c.head(deg*abs(sin((t-at)/.45*pi)))
def shake(c,t,at,n=2,deg=12):
    if at<t<at+n*.6: c.head(0,0,deg*sin((t-at)/.6*2*pi))
def talk_hands(c,t,d='R',k=1):
    """restless hand while speaking"""
    c.hand_to(d,.02+.10*nz(t,41,.9),.50+.12*nz(t,42,1.1),-.40+.16*nz(t,43,1.3),k,palm=(-.8,.1,.55+.6*nz(t,44,.9))); c.p('wrist.'+d,12*nz(t,45,1.5)*k); fist(c,d,16+9*nz(t,46,1.2))
def walk(c,t,start,x,y,heading=0,speed=1.1,stop=None,swing=1,step=None):
    """walk from (x,y) starting at second `start`. heading 0 = towards -Y, 90 = towards +X, 180 = away. `stop`: second at which it stands still.
    Every foot stays exactly where it lands. Covers speed*(stop-start-0.5) metres"""
    r=.5; D=step*2 if step else c.leg*(.62+.62*min(speed,2.2)); T=max(0,t-start); go=lambda q: speed*(q*q/(2*r) if q<r else q-r/2)
    if stop is None: end=1e9; d=go(T)
    else:
        N=stop-start; assert N>1,'a walk with a stop needs more than a second'; end=speed*(N-r); m=max(1,round(end/(D/2))); D=2*end/m; T=min(T,N); d=go(T) if T<N-r else end-speed*(N-T)**2/(2*r)
    amp=min(ss(0,1,d/(D*.25)),1-ss(end-D*.25,end,d)); a=rad(heading); w=2*pi*d/D; low=amp*(.047-.030*cos(2*w))*c.leg; c.place(x+sin(a)*d,y-cos(a)*d,heading,-low)
    M=c.bind; ball=lambda s: M[c.toes[s][0]].translation-M['foot.'+s].translation
    for s,o in(('L',0),('R',.5)):
        n=int((d/D-o+.3)//1); at=lambda i:max(0,min(end,(i+o)*D)); lo,hi=(n+o+.3)*D,(n+o+.7)*D; u=d # standing from (n+o-.3)D to (n+o+.3)D, swinging until (n+o+.7)D
        off=at(n); up=0; b=ball(s)
        A,B=max(lo,0),min(hi,end)
        if at(n)==at(n+1) or u<=lo or B<=A: # on the floor, heel rising near the end of the step
            q=26*ss(lo-.22*D,lo,u) if at(n+1)>at(n) else 0
            if n+o<=0 and lo-.22*D<0: q*=ss(0,max(.01,lo),u)
            if at(n)>at(n-1) and u<(n+o-.2)*D and u<end: q=-14*(1-ss((n+o-.3)*D,(n+o-.2)*D,u))*amp
        else:
            z=(u-A)/(B-A); off=at(n)+(at(n+1)-at(n))*ss(0,1,z); q0=26 if lo>0 else 0; e=-14*amp if hi<=end else 0; q=q0*(1-ss(0,.6,z))+e*ss(.55,1,z); up=.055*sin(pi*z)*c.leg
        # heel up: turn about the ball of the foot; toes up: turn about the heel
        if q>0: v=b-Matrix.Rotation(rad(q),3,'X')@b; dz=v.z; dy=v.y
        elif q<0: h=V((0,.045,b.z)); v=h-Matrix.Rotation(rad(q),3,'X')@h; dz=v.z; dy=v.y
        else: dz=dy=0
        c.feet[s]=(off-d-dy,up+dz+low,q)
        f=sin(w+(0 if s=='L' else pi)); c.swing[s]=(4-22*f)*amp*swing
    c.p('spine03',2.5*amp,0,-5*sin(w)*amp); c.p('spine01',0,1.6*cos(w)*amp,2*sin(w)*amp)
