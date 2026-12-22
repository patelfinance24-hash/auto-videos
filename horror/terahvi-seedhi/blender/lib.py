import bpy, math, random, colorsys
from math import sin,cos,pi,radians as rad,sqrt
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
import warnings; warnings.filterwarnings('ignore')
def clamp(x,a=0,b=1): return max(a,min(b,x))
def lerp(a,b,t): return a+(b-a)*t
def sm(t): t=clamp(t); return t*t*(3-2*t)
def ramp(t,a,b): return sm((t-a)/(b-a)) if b!=a else float(t>=a)
def hexc(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
_m={}
def mat(name,col='#888888',rough=.7,bump=0,scale=60,emit=0,spec=.3,stripes=None,var=0,sheen=0,coat=0,wood=False,sss=0):
    if name in _m: return _m[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N['Principled BSDF']; c=hexc(col) if isinstance(col,str) else col
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Specular IOR Level'].default_value=spec
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if coat: b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    if bump or var or wood or stripes:
        tc=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=2
        src=tc.outputs['Object']
        if wood:
            mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=wood if isinstance(wood,tuple) else (.6,8,8); L.new(src,mp.inputs[0]); src=mp.outputs[0]
        L.new(src,no.inputs['Vector'])
        if bump:
            bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01
            L.new(no.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
        out=None
        if stripes:
            c2=hexc(stripes[0]); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sx.inputs[0])
            ma=N.new('ShaderNodeMath'); ma.operation='MULTIPLY'; ma.inputs[1].default_value=stripes[1]; L.new(sx.outputs[2],ma.inputs[0])
            si=N.new('ShaderNodeMath'); si.operation='SINE'; L.new(ma.outputs[0],si.inputs[0])
            gt=N.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=stripes[2]; L.new(si.outputs[0],gt.inputs[0])
            mx=N.new('ShaderNodeMixRGB'); mx.inputs[1].default_value=(*c,1); mx.inputs[2].default_value=(*c2,1); L.new(gt.outputs[0],mx.inputs[0]); out=mx.outputs[0]
        if var or wood:
            v=var or .35
            mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7
            mr.inputs['To Min'].default_value=1-v; mr.inputs['To Max'].default_value=1+v*.6; L.new(no.outputs[0],mr.inputs[0])
            mu=N.new('ShaderNodeMixRGB'); mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1
            if out: L.new(out,mu.inputs[1])
            else: mu.inputs[1].default_value=(*c,1)
            L.new(mr.outputs[0],mu.inputs[2]); out=mu.outputs[0]
        if out: L.new(out,b.inputs['Base Color'])
    _m[name]=m; return m
def emis(m,s): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=s
def link(o,parent=None,m=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    if m: o.data.materials.append(m)
    return o
def empty(name='e',parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); link(o,parent); o.location=loc; return o
def mesh(vs,fs,name='m',parent=None,m=None,smooth=True,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1)):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update(); o=bpy.data.objects.new(name,me); link(o,parent,m); o.location=loc;o.rotation_euler=rot;o.scale=scale; return o
def sph(seg=32,ring=18,fn=None,zmin=-1,zmax=1):
    vs=[];fs=[]
    a0=math.asin(zmin);a1=math.asin(zmax)
    for j in range(ring+1):
        a=lerp(a0,a1,j/ring)
        for i in range(seg):
            t=2*pi*i/seg; p=V((cos(a)*cos(t),cos(a)*sin(t),sin(a))); vs.append(fn(p) if fn else p)
    for j in range(ring):
        for i in range(seg):
            k=(i+1)%seg; fs.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    return vs,fs
def ball(r=1,loc=(0,0,0),parent=None,m=None,scale=(1,1,1),rot=(0,0,0),seg=24,name='ball'):
    vs,fs=sph(seg,seg//2); return mesh([v*r for v in vs],fs,name,parent,m,True,loc,rot,scale)
def cap(r,ang,parent,m,loc=(0,0,0),rot=(0,0,0),hole=0):
    vs=[];fs=[];n=24;R=5
    for j in range(R+1):
        a=lerp(hole,ang,j/R)
        for i in range(n): t=2*pi*i/n; vs.append((r*sin(a)*cos(t),-r*cos(a),r*sin(a)*sin(t)))
    for j in range(R):
        for i in range(n): k=(i+1)%n; fs.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    return mesh(vs,fs,'cap',parent,m,True,loc,rot)
def lathe(prof,parent=None,m=None,ys=1,seg=32,loc=(0,0,0),wob=None,name='lathe'):
    # smooth profile by catmull
    P=[]
    for i in range(len(prof)-1):
        p0=prof[max(i-1,0)];p1=prof[i];p2=prof[i+1];p3=prof[min(i+2,len(prof)-1)]
        for k in range(5):
            t=k/5; P.append(tuple(.5*((2*p1[c])+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t*t+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t**3) for c in (0,1)))
    P.append(prof[-1]); vs=[];fs=[]
    for z,r in P:
        for i in range(seg):
            t=2*pi*i/seg; rr=max(r,0.001)*(1+(wob(t,z) if wob else 0)); vs.append((rr*cos(t),rr*sin(t)*ys,z))
    n=len(P)
    for j in range(n-1):
        for i in range(seg): k=(i+1)%seg; fs.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    fs.append(tuple(range(seg-1,-1,-1))); fs.append(tuple((n-1)*seg+i for i in range(seg)))
    return mesh(vs,fs,name,parent,m,True,loc)
def box(sx,sy,sz,loc=(0,0,0),parent=None,m=None,rot=(0,0,0),bev=.01,name='box'):
    x,y,z=sx/2,sy/2,sz/2
    vs=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    fs=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(vs,fs,name,parent,m,False,loc,rot)
    if bev:
        md=o.modifiers.new('b','BEVEL'); md.width=min(bev,min(sx,sy,sz)*.4); md.segments=2
    return o
def tube(splines,depth,parent=None,m=None,res=3,cyc=False,name='tube',caps=True):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=depth; c.bevel_resolution=res; c.use_fill_caps=caps
    for pts in splines:
        s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=cyc; s.use_smooth=True
        for p,q in zip(s.points,pts): p.co=(q[0],q[1],q[2],1); p.radius=q[3] if len(q)>3 else 1
    o=bpy.data.objects.new(name,c); return link(o,parent,m)
def settube(o,k,pts):
    s=o.data.splines[k]
    for p,q in zip(s.points,pts):
        p.co=(q[0],q[1],q[2],1)
        if len(q)>3: p.radius=q[3]
def bez(a,b,c,d,n,r=lambda t:1):
    out=[]
    for i in range(n):
        t=i/(n-1);u=1-t; p=V(a)*u**3+V(b)*3*u*u*t+V(c)*3*u*t*t+V(d)*t**3; out.append((*p,r(t)))
    return out
def ik(s,h,l1,l2,pole):
    s=V(s);h=V(h);d=h-s;L=d.length; mx=(l1+l2)*.995
    if L>mx: d=d*(mx/L);h=s+d;L=mx
    L=max(L,abs(l1-l2)+.01,.001); a=clamp((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1)
    n=d.normalized(); p=V(pole)-n*V(pole).dot(n); p=p.normalized() if p.length>1e-4 else V((0,1,0))
    return s+n*(l1*a)+p*(l1*sqrt(max(0,1-a*a))),h
def limbpts(s,e,h,n=12):
    # quadratic-smoothed bend through elbow
    s,e,h=V(s),V(e),V(h); a=s.lerp(e,.62); b=e.lerp(h,.38); out=[s,s.lerp(e,.3)]
    for i in range(n-4):
        t=i/(n-5);u=1-t; out.append(a*u*u+e*2*u*t+b*t*t)
    out+=[e.lerp(h,.7),h]; return out

SK={'boy':'#DB9A6B','girl':'#E2A67B','maa':'#D39468','fake':'#A9907F'}
class Puppet:
    """Stop-motion puppet. Faces -Y at yaw 0."""
    def __init__(s,name,kind):
        s.name=name;s.kind=kind
        s.root=empty(name); s.B=empty(name+'_B',s.root); s.H=empty(name+'_H',s.B)
        K=dict(boy=dict(R=.232,hip=.44,sh=.80,neck=1.0,shw=.115,al=(.17,.17),ll=.215,ar=.034,lr=.045),
               girl=dict(R=.222,hip=.35,sh=.64,neck=.82,shw=.095,al=(.14,.14),ll=.172,ar=.029,lr=.036),
               maa=dict(R=.208,hip=.80,sh=1.23,neck=1.35,shw=.15,al=(.25,.24),ll=.4,ar=.038,lr=.05),
               shade=dict(R=.21,hip=1.15,sh=1.95,neck=2.2,shw=.19,al=(.62,.62),ll=.6,ar=.026,lr=.04))[kind]
        s.__dict__.update(K); s.K=K
        sk=s.skin=mat('skin_'+name,SK.get(kind,'#0b0b10'),.55 if kind!='shade' else .45,.12,35,spec=.35,var=.05)
        s.B.location=(0,0,s.hip); s.neckz=s.neck-s.hip
        s.H.location=(0,0,s.neckz); s.H.scale=(s.R,)*3
        s.mo=dict(o=0,w=.26,sm=0); s.hidden=False
        getattr(s,'body_'+kind)(); s.head(); getattr(s,'hair_'+kind)(); s.arms()
        s.cur={}
    # ---- head
    def shape(s,p):
        x,y,z=p
        if s.kind=='shade':
            q=V((x*.78,y*.82,z*1.28)); 
            if z<0: q.x*=1-.28*(-z)**1.5
            return q
        k=1+.15*math.exp(-((z+.46)/.36)**2); 
        w={'boy':1.02,'girl':1.04,'maa':.94}[s.kind]
        q=V((x*k*w,y*.95,z*(1.0 if z>0 else (.93 if s.kind!='maa' else 1.04))))
        if z<-.55: q.x*=1-.22*(-z-.55)
        return q
    def head(s):
        H=s.H; C=s.C=empty('hc',H,(0,0,.86)); sk=s.skin
        vs,fs=sph(48,30,s.shape); s.hm=mesh(vs,fs,'head',C,sk); s.bvh=BVHTree.FromPolygons([V(v) for v in vs],fs)
        if s.kind!='shade':
            tube([[(0,0,-.45),(0,.02,.1)]],.27 if s.kind!='maa' else .24,H,sk)
            ball(.105,(0,s.sy(0,-.17)-.02,-.17),C,sk,(1.05,1,.85))
            for x in(-1,1): ball(.2,(x*1.02*(1.0 if s.kind!='maa' else .92),.05,-.08),C,sk,(.38,.75,1.1)); 
            bl=mat('blush','#B9563F',.8,spec=.1)
        er=s.er={'boy':.262,'girl':.285,'maa':.225,'shade':.2}[s.kind]; ex=s.ex={'boy':.35,'girl':.365,'maa':.33,'shade':.3}[s.kind]
        white=mat('eyew','#F1ECE2',.2,spec=.6,coat=.5) if s.kind!='shade' else mat('eyeglow','#FFF4D8',.5,emit=7)
        ic=mat('iris_'+s.kind,{'boy':'#4A2A14','girl':'#5B3216','maa':'#3B2112','shade':'#111111'}[s.kind],.25)
        blk=mat('pupil','#050505',.15); gl=mat('glint','#FFFFFF',.3,emit=3)
        s.eyes=[];s.lids=[];s.brows=[];s.white=[]
        for x in(-1,1):
            c=V((x*ex,s.sy(x*ex,.06)+er*.62,.06)); E0=empty('eye0',C,c); w=ball(er,(0,0,0),E0,white); s.white.append(w)
            E=empty('eye',E0); 
            if s.kind=='shade': cap(er*1.02,rad(9),E,blk)
            else:
                a=cap(er*1.015,rad(37 if s.kind!='maa' else 34),E,ic); b=cap(er*1.028,rad(20),E,blk); g=cap(er*1.045,rad(7.5),E0,gl,rot=(rad(-15),0,rad(-14)))
                s.eyes_parts=getattr(s,'eyes_parts',[])+[a,b,g]
            s.eyes.append(E)
            vu,fu=sph(28,9,None,0,1); vl,fl=sph(28,9,None,-1,0)
            U=mesh([v*er*1.09 for v in vu],fu,'lidU',E0,sk if s.kind!='shade' else s.skin); Lw=mesh([v*er*1.075 for v in vl],fl,'lidL',E0,sk)
            if s.kind!='shade':
                tube([[(er*1.1*cos(t),-er*1.1*sin(t),0) for t in [pi*i/16 for i in range(1,16)]]],er*(.055 if s.kind!='boy' else .035),U,mat('lash','#140C08',.6))
            s.lids.append((U,Lw))
            if s.kind!='shade':
                bz=.41; bw=ball(1,(x*ex,s.sy(x*ex,bz)-.01,bz),C,mat('brow_'+s.kind,'#1A0F0A',.9),(.19,.05,.042 if s.kind!='boy' else .055)); s.brows.append((bw,x,bz))
        # mouth
        s.n=15; n=s.n
        cav=mat('cav','#2A0608',.6); teeth=mat('teeth','#F2EBDD',.3) if s.kind!='shade' else mat('fang','#FFF1CF',.4,emit=4); tong=mat('tongue','#B5444A',.5)
        def strip(m,nm):
            vs=[(0,0,0)]*(2*n); fs=[(i,i+1,n+i+1,n+i) for i in range(n-1)]; return mesh(vs,fs,nm,C,m)
        s.mc=strip(cav,'cavity'); s.mt=strip(teeth,'teeth'); s.mg=strip(tong,'tongue')
        s.nf=27; s.mf=mesh([(0,0,0)]*(s.nf*4),[(4*i+a,4*i+b,4*i+c) for i in range(s.nf) for a,b,c in((0,1,2),)],'fangs',C,mat('fang2','#FFF1CF',.4,emit=3),False)
        lipm=mat('lip_'+s.name,{'boy':'#A3573F','girl':'#B4574A','maa':'#8E2F33','shade':'#050507'}[s.kind],.45); s.lip=tube([[(0,0,0)]*(2*n-2)],.022 if s.kind!='maa' else .032,C,lipm,2,True)
        s.fangs=0; s.setmouth()
    def sy(s,x,z):
        h=s.bvh.ray_cast(V((x,-3,z)),V((0,1,0))); return h[0].y if h[0] else -.4
    def setmouth(s,o=None,w=None,sm_=None):
        m=s.mo
        if o is not None:m['o']=o
        if w is not None:m['w']=w
        if sm_ is not None:m['sm']=sm_
        o,w,smi=m['o'],m['w'],m['sm']; n=s.n; zc={'boy':-.50,'girl':-.50,'maa':-.52,'shade':-.52}[s.kind]
        up=[];lo=[]
        for i in range(n):
            u=-1+2*i/(n-1); x=w*sin(u*pi/2)*1.0; q=sqrt(max(0,1-(x/w)**2)); base=zc+smi*.17*((x/w)**2-.35)
            zu=base+o*.32*q+.004; zl=base-o*.72*q-.004; up.append((x,zu));lo.append((x,zl))
        P=lambda x,z,d:(x,s.sy(x,z)-d,z)
        def put(ob,a,b,d):
            co=[c for p in ([P(x,z,d) for x,z in a]+[P(x,z,d) for x,z in b]) for c in p]; ob.data.vertices.foreach_set('co',co); ob.data.update()
        put(s.mc,up,lo,.012)
        t=min(.085,o*.42)
        if s.fangs or s.kind=='shade': t=0
        put(s.mt,[(x*.94,z-.004) for x,z in up],[(x*.94,max(z-t,l[1])) for (x,z),l in zip(up,lo)],.018)
        g=o*.38; put(s.mg,[(x*.7,min(z+g*(1-(x/w)**2),u[1])) for (x,z),u in zip(lo,up)],[(x*.7,z+.004) for x,z in lo],.016)
        s.mt.hide_render=t<.012; s.mg.hide_render=o<.1 or bool(s.fangs)
        s.mf.hide_render=not(s.fangs or s.kind=='shade') or o<.05
        if not s.mf.hide_render:
            co=[]; 
            def at(x,arr):
                for a,b in zip(arr,arr[1:]):
                    if a[0]<=x<=b[0]+1e-9: k=(x-a[0])/max(1e-9,b[0]-a[0]); return lerp(a[1],b[1],k)
                return arr[-1][1]
            h=s.nf//2+1
            for i in range(s.nf):
                top=i<h; c=h if top else s.nf-h; j=i if top else i-h; wd=1.9*w/c; xx=-.95*w+wd*(j+.5)
                x0,x1=max(-w,xx-wd*.5),min(w,xx+wd*.5); u=at(xx,up);l=at(xx,lo); hh=(u-l)*.56*(1+.25*sin(i*2.7))
                if top: a,b,cc=(x0,at(x0,up)),(x1,at(x1,up)),(xx,u-hh)
                else: a,b,cc=(x0,at(x0,lo)),(x1,at(x1,lo)),(xx,l+hh)
                for p in(a,b,cc,cc): co+=P(p[0],p[1],.026)
            s.mf.data.vertices.foreach_set('co',co); s.mf.data.update()
        loop=[(*P(x,z,.012),1) for x,z in up]+[(*P(x,z,.012),1) for x,z in lo[-2:0:-1]]
        settube(s.lip,0,loop)
    # ---- hair
    def scalp(s,m,hair=.5,slope=.86,off=1.045):
        vs,fs=sph(48,30,s.shape); keep=lambda v:v[2]>hair-slope*(v[1]+.85)
        fs=[f for f in fs if sum(keep(vs[i]) for i in f)>=3]; mesh([V(v)*off for v in vs],fs,'scalp',s.C,m)
    def clumps(s,m,defs,depth,n=7):
        sp=[]
        for a,b,lift,r in defs:
            a,b=V(a).normalized(),V(b).normalized(); pts=[]
            for i in range(n):
                t=i/(n-1); d=a.lerp(b,t).normalized(); q=V(s.shape(d))*(1.02+lift*sin(pi*min(1,t*1.0))*1+lift*.6*t)
                pts.append((*q,r*(.75+.5*sin(pi*t))*(1-t**4*.95)))
            sp.append(pts)
        return tube(sp,depth,s.C,m,2)
    def hair_boy(s):
        m=mat('hairB','#1B110C',.55,.35,30,spec=.5); s.scalp(m,.60); rnd=random.Random(4); D=[]
        for i in range(17):
            x=lerp(-.85,.85,i/16)+rnd.uniform(-.05,.05); D.append(((x*.25+.1,.1,1),(x+.18,-.85,.66+rnd.uniform(-.09,.1)-abs(x)*.28),.10+rnd.random()*.08,1))
        for i in range(22):
            t=lerp(-.35,pi+.35,i/21); D.append(((0,.15,1),(cos(t),sin(t)*.9,-.12+rnd.uniform(-.2,.15)),.07+rnd.random()*.07,1.05))
        for i in range(8): t=2*pi*i/8; D.append(((0.05,.1,1),(cos(t)*.6,sin(t)*.6+.1,.9),.22,.8))
        s.clumps(m,D,.13)
    def hair_girl(s):
        m=mat('hairG','#20130D',.45,.3,30,spec=.55); s.scalp(m,.62,.9,1.05); D=[]
        for sd in(-1,1):
            for i in range(9):
                t=i/8; D.append(((sd*.04,-.55+t*1.1,.9),(sd*1.0,-.62+t*.75,.12-.25*t),.055,1))
            for i in range(4): D.append(((sd*.03,-.75,.62),(sd*(.35+.2*i),-.85+.05*i,.60-.10*i),.05,.8))
        s.clumps(m,D,.13); s.tails=[]
        rib=mat('ribbon','#D8263A',.5,sheen=.5)
        for sd in(-1,1):
            T=empty('tail',s.C,(sd*1.03,.2,.05)); s.tails.append((T,sd))
            sp=[bez((0,0,0),(sd*.4,.05,.25),(sd*.62,.1,-.35),(sd*.42,0,-1.05),9,lambda t:(.55+.9*sin(pi*min(1,t*1.15+.1)))*(1-t**5))]
            for k in range(3): sp.append(bez((0,0,0),(sd*.45,.05+.12*cos(k*2.1),.2),(sd*.66,.1+.14*cos(k*2.1),-.35),(sd*(.42+.1*sin(k*2)),.08*cos(k*3),-1.0-.06*k),9,lambda t:(.35+.6*sin(pi*min(1,t*1.1+.1)))*(1-t**5)))
            tube(sp,.17,T,m,2); ball(.13,(sd*.03,0,.03),T,rib,(.8,1.2,1.2))
            for q in(-1,1): ball(.17,(sd*.1,-.03,.06+q*.19),T,rib,(.45,.8,1),rot=(q*.5,0,0))
    def hair_maa(s):
        m=mat('hairM','#120B08',.38,.25,30,spec=.6); s.scalp(m,.50,.80,1.05); D=[]
        for sd in(-1,1):
            for i in range(10):
                t=i/9; D.append(((sd*.03,-.62+t*1.2,.85),(sd*.98,-.5+t*1.0,-.02-.1*t),.05,1))
        s.clumps(m,D,.13); ball(.42,(0,1.0,.1),s.C,m,(1.1,.8,1)); 
        ball(.05,(0,s.sy(0,.33)-.005,.33),s.C,mat('bindi','#C4122B',.4),(1,.4,1))
        g=mat('gold','#D9A441',.3,spec=.8)
        for sd in(-1,1): ball(.07,(sd*.97,-.02,-.36),s.C,g); ball(.045,(sd*.97,-.02,-.5),s.C,g)
        tube([[(-.02,s.sy(0,z)-.055,z) for z in(.95,.8,.62)]],.02,s.C,mat('sindoor','#C4122B',.6))
    def hair_shade(s):
        m=mat('hairS','#060609',.5,spec=.4); D=[]; rnd=random.Random(2); sp=[]
        for i in range(30):
            t=2*pi*i/30+.1; 
            if abs(((t+pi/2+pi)%(2*pi))-pi)<.62: continue
            L=rnd.uniform(1.6,2.9); a=V((cos(t)*.45,sin(t)*.45,1.05)); 
            sp.append(bez(a,(cos(t)*.95,sin(t)*1.0,.8),(cos(t)*1.0,sin(t)*1.05,-.6),(cos(t)*(.8+rnd.random()*.3),sin(t)*.9,-L+.6),9,lambda q:(.8+.4*sin(pi*q))*(1-q**3*.93)))
        s.hs=tube(sp,.12,s.C,m,2)
        ball(1,(0,.05,.18),s.C,m,(.84,.86,1.17))
    # ---- bodies (B local: z=0 at hips)
    def body_boy(s):
        sw=mat('sweater','#D99A21',.95,.6,90,stripes=('#8E2F1D',58,.45),sheen=.4,spec=.1); s.sleeve=mat('sweater2','#D99A21',.95,.6,90,sheen=.4,spec=.1)
        lathe([(-.05,.10),(-.03,.135),(.05,.142),(.2,.135),(.33,.118),(.42,.075),(.47,.062),(.50,.058)],s.B,sw,.82)
        tube([[(.064*cos(t),.054*sin(t),.474) for t in [2*pi*i/20 for i in range(20)]]],.024,s.B,s.sleeve,3,True)
        s.pant=mat('pyjama','#27406B',.9,.4,80,spec=.1); lathe([(-.09,.06),(-.06,.115),(.0,.132),(.04,.13)],s.B,s.pant,.85); s.shoe=mat('shoeB','#7A3B22',.5); s.legs(1.45)
    def body_girl(s):
        fr=mat('frock','#B3202E',.85,.45,80,sheen=.5,spec=.15); s.sleeve=fr
        lathe([(-.15,.205),(-.145,.215),(-.05,.165),(.06,.118),(.14,.10),(.25,.098),(.32,.08),(.38,.052),(.41,.045)],s.B,fr,.85,48,wob=lambda t,z:.055*sin(t*9)*clamp((.08-z)/.2))
        w=mat('collar','#F0E6D2',.8,.3,80); 
        for sd in(-1,1): ball(.062,(sd*.043,-.045,.35),s.B,w,(1,.7,.28),rot=(.7,sd*.35,0))
        lathe([(.095,.112),(.12,.113),(.135,.108)],s.B,w,.87)
        s.pant=s.skin; s.shoe=mat('shoeG','#1C1C24',.3,coat=.4); s.legs(1.0,sock=mat('sock','#F0E6D2',.9))
    def body_maa(s):
        sa=mat('saree' if s.name!='fake' else 'saree','#0F6B66',.75,.35,70,sheen=.5,spec=.2,var=.12); s.sleeve=mat('blouse','#7C1F3A',.7,.3,80,sheen=.4)
        go=mat('zari','#CF9A3A',.4,.3,120,spec=.6)
        fold=lambda t,z:.05*sin(t*11+z*2)*clamp((.0-z)/.5)
        lathe([(-.79,.245),(-.77,.25),(-.5,.215),(-.2,.19),(0,.178),(.08,.150)],s.B,sa,.85,64,wob=fold)
        lathe([(-.795,.252),(-.78,.256),(-.75,.252)],s.B,go,.85,64,wob=fold)
        lathe([(.02,.150),(.1,.135),(.2,.148),(.32,.155),(.42,.13),(.47,.07),(.5,.052)],s.B,s.sleeve,.78)
        # pallu: band wrapped from right hip over left shoulder and down the back
        path=[]
        for i in range(25):
            t=i/24
            if t<.55: u=t/.55; a=lerp(-pi*.02,-pi*.78,u); z=lerp(.05,.45,u**1.2); r=lerp(.165,.135,u)
            else: u=(t-.55)/.45; a=lerp(-pi*.78,-pi*1.38,min(1,u*1.6)); z=lerp(.45,-.45,max(0,u-.12)/.88) if u>.12 else .465; r=lerp(.14,.215,u)
            path.append((a,z,r))
        for k,(m,w0,w1,of) in enumerate(((sa,-.09,.09,.012),(go,.085,.105,.014),(go,-.105,-.085,.014))):
            vs=[];fs=[]
            for j,(a,z,r) in enumerate(path):
                for q in range(5):
                    w=lerp(w0,w1,q/4); t=j/24; aa=a+ (w*2.2 if t>.5 else w*.8); zz=z+(w if t<.5 else w*.1); rr=r+of+.004*sin(q*2.2+j*.3); vs.append((rr*cos(aa),rr*sin(aa)*.85,zz))
            for j in range(24):
                for q in range(4): a=j*5+q; fs.append((a,a+1,a+6,a+5))
            o=mesh(vs,fs,'pallu',s.B,m); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.008
        s.pant=sa; s.shoe=mat('shoeM','#5A3018',.6); s.leg=None; s.feet=[]
        for x in(-1,1): s.feet.append(ball(.06,(x*.08,-.09,.03),s.root,s.shoe,(.8,1.7,.55)))
    def body_shade(s):
        m=mat('shadeB','#07070B',.62,.5,14,spec=.35,sheen=.25); s.sleeve=m
        rnd=random.Random(5); ph=[rnd.random()*6 for _ in range(4)]
        lathe([(-1.14,.40),(-1.1,.38),(-.7,.24),(-.3,.17),(.1,.14),(.5,.17),(.75,.18),(.88,.10),(1.0,.05),(1.12,.05)],s.B,m,.8,64,wob=lambda t,z:(.16*sin(t*7+ph[0])+.1*sin(t*13+ph[1]))*clamp((-.2-z)/.8))
        sp=[]
        for i in range(26):
            t=2*pi*i/26; sp.append(bez((cos(t)*.12,sin(t)*.09,-.1+.25*rnd.random()),(cos(t)*.25,sin(t)*.2,-.7),(cos(t)*.34,sin(t)*.28,-1.0),(cos(t)*(.42+.12*rnd.random()),sin(t)*.36,-1.13),6,lambda q:1.2*(1-q*.8)))
        tube(sp,.035,s.B,m,2); s.leg=None; s.feet=[]; s.shoe=m; s.pant=m
    def legs(s,k,sock=None):
        n=12; s.leg=[];s.feet=[];s.legk=k
        for x in(-1,1):
            l=tube([[(0,0,0,k)]*n],s.lr,s.root,s.pant,4); s.leg.append(l)
            F=empty('foot',s.root); s.feet.append(F)
            ball(.062,(0,-.035,.032),F,s.shoe,(.85,1.5,.62)); ball(.06,(0,-.035,.008),F,mat('sole','#D8CBB0' if s.kind=='boy' else '#111118',.7),(.92,1.56,.25))
            if sock: tube([[(0,0,.03),(0,0,.095)]],s.lr*1.18,F,sock,4)
    def arms(s):
        s.arm=[];s.slv=[];s.hands=[]; n=12
        for x in(-1,1):
            s.arm.append(tube([[(0,0,0,1)]*n],s.ar,s.B,s.skin,4)); s.slv.append(tube([[(0,0,0,1)]*n],s.ar*(1.38 if s.kind!='shade' else 1.1),s.B,s.sleeve,4))
            ball(s.ar*(1.5 if s.kind!='girl' else 1.75),(x*s.shw*.97,0,s.sh-s.hip),s.B,s.sleeve,(1,1,1.05))
            h=empty('hand',s.B); s.hands.append(h); q=s.ar/.034
            if s.kind!='shade':
                ball(.04*q,(0,0,-.03*q),h,s.skin,(.62,1,1.05)); sp=[]
                for i in range(4): y=(i-1.5)*.021*q; sp.append([(0,y,-.05*q,1),(-x*.004,y*1.25,-.085*q,1),(-x*.012,y*1.35,-(.112-.006*abs(i-1.4))*q,.8)])
                sp.append([(0,-.03*q,-.02*q,1.1),(-x*.01,-.052*q,-.045*q,1),(-x*.014,-.058*q,-.07*q,.85)])
                tube(sp,.0115*q,h,s.skin,3)
                if s.kind=='maa': tube([[(.045*cos(t),.045*sin(t),.03+d) for t in [2*pi*i/16 for i in range(16)]] for d in(0,.014,.028)],.005,h,mat('bangle','#C4122B',.25,coat=.5),2,True)
            else:
                ball(.045,(0,0,-.03),h,s.skin,(.6,1,1.2)); sp=[]
                for i in range(5): y=(i-2)*.03; sp.append([(0,y,-.05,1.2),(-x*.03,y*2.2,-.17,1.15),(-x*.0,y*3.0,-.30,.9),(x*.05,y*3.2,-.42,.15)])
                s.claw=tube(sp,.013,h,s.skin,3)
    # ---- pose
    D=dict(pos=(0,0,0),yaw=0,lean=0,side=0,twist=0,bob=0,hy=0,hp=0,hr=0,ex=0,ey=0,open=1.0,squint=0,blink=0,brow=0,anger=0,mo=0,mw=.26,smile=.1,hl=None,hr_=None,walk=None,feet=None,scale=1,fangs=0,white=0,hrot=0,spread=.02)
    def pose(s,**k):
        p={**s.D,**k}; s.cur=p
        s.root.location=p['pos']; s.root.rotation_euler=(0,0,rad(p['yaw'])); s.root.scale=(p['scale'],)*3
        bob=p['bob']; fl=[V((-1*(s.shw*.62),0,0)),V((s.shw*.62,0,0))]; armsw=0
        if p['walk'] is not None:
            ph=p['walk']*2*pi; st=s.ll*.62
            for i,o in((0,0),(1,pi)):
                fl[i]+=V((0,-st*sin(ph+o),max(0,cos(ph+o))*s.ll*.35))
            bob+=abs(cos(ph))*.02-.015; armsw=sin(ph)*.09
        s.B.location=(0,0,s.hip+bob); s.B.rotation_euler=(rad(p['lean']),rad(p['side']),rad(p['twist']))
        s.H.rotation_euler=Euler((rad(-p['hp']),rad(p['hr']),rad(p['hy'])),'YXZ' if 0 else 'XYZ')
        for i,x in enumerate((-1,1)):
            s.eyes[i].rotation_euler=(rad(-p['ey']),0,rad(p['ex']))
            o=clamp(p['open']*(1-p['blink']),0,1.35); U,Lw=s.lids[i]
            U.rotation_euler=(rad(lerp(9,-44,o)),rad(-x*p['anger']*16),0); Lw.rotation_euler=(rad(lerp(9,40,o)-p['squint']*22),0,0)
        for bw,x,bz in s.brows:
            z=bz+p['brow']*.13-p['anger']*.05; bw.location=(x*s.ex,s.sy(x*s.ex,z)-.012,z); bw.rotation_euler=(0,rad(x*(p['anger']*22-p['brow']*9)) ,0)
        s.fangs=p['fangs']; s.setmouth(p['mo'],p['mw'],p['smile'])
        if s.kind!='shade':
            for e in s.eyes_parts: e.hide_render=p['white']>.5
            wm=mat('eyew') if p['white']<=.5 else mat('eyewhite','#FFFFFF',.4,emit=2.2)
            for w in s.white:
                if w.data.materials[0]!=wm: w.data.materials[0]=wm
        l1,l2=s.al
        rest=l1+l2
        for i,x in enumerate((-1,1)):
            sh=V((x*s.shw,0,s.sh-s.hip)); t=p['hl'] if i==0 else p['hr_']
            if t is None: h=sh+V((x*rest*.28,-rest*.16+armsw*x*(1 if s.kind!='shade' else 0),-rest*.9))
            else: h=V((t[0],t[1],t[2]-0))
            e,h=ik(sh,h,l1,l2,(x*.55,.9,-.55)); P=limbpts(sh,e,h); n=len(P)
            settube(s.arm[i],0,[(*q,lerp(1.05,.82,j/(n-1))) for j,q in enumerate(P)])
            f=.93 if s.kind in('boy','shade') else (.45 if s.kind=='maa' else .38); S=[]
            for j in range(n):
                a=j/(n-1)*f*(n-1); k0=min(int(a),n-2); S.append((*P[k0].lerp(P[k0+1],a-k0),lerp(1.12,1.0,j/(n-1)) if s.kind!='girl' else lerp(1.3,1.55,j/(n-1))))
            settube(s.slv[i],0,S)
            d=(P[-1]-P[-2]).normalized(); hd=s.hands[i]; hd.location=h; hd.rotation_mode='QUATERNION'
            hd.rotation_quaternion=V((0,0,-1)).rotation_difference(d)@Euler((0,0,rad(p['hrot'])*x)).to_quaternion()
        if s.leg:
            bm=Matrix.LocRotScale(s.B.location,s.B.rotation_euler,None)
            for i,x in enumerate((-1,1)):
                f=V(p['feet'][i]) if p['feet'] else fl[i]
                hp=bm@V((x*s.shw*.6,0,-.02)); an=f+V((0,0,.07)); kn,an=ik(hp,an,s.ll,s.ll,(x*.12,-1,.1)); P=limbpts(hp,kn,an); n=len(P); k=s.legk
                settube(s.leg[i],0,[(*q,k*lerp(1.12,.92,j/(n-1))) for j,q in enumerate(P)]); s.feet[i].location=an-V((0,0,.07))
        if s.kind=='girl':
            for T,sd in s.tails: T.rotation_euler=(rad(p['lean']*.6+p.get('tail',0)),rad(sd*4+p['hr']*.5),0)
    def hide(s,h=True):
        if s.hidden==h: return
        s.hidden=h
        def r(o):
            o.hide_viewport=h
            if not h or True:
                o['h']=h
            for c in o.children: r(c)
        def coll(o):
            yield o
            for c in o.children: yield from coll(c)
        for o in coll(s.root):
            if o.type!='EMPTY':
                o.hide_render=h
        s.root.location=(0,0,-50) if h else s.root.location
def doll(parent=None):
    D=empty('doll',parent); fr=mat('dollfrock','#E0B22F',.9,.4,150); sk=mat('dollskin','#E7C6A0',.9,.3,150); y=mat('yarn','#7A2E1A',.95,.6,150)
    lathe([(-.1,.055),(-.095,.058),(0,.03),(.03,.02)],D,fr,1,20); ball(.045,(0,0,.065),D,sk)
    for x in(-1,1):
        ball(.009,(x*.016,-.041,.07),D,mat('btn','#111111',.2)); tube([[(x*.02,0,.02),(x*.055,-.01,-.02)]],.011,D,sk); tube([[(x*.02,0,-.09),(x*.024,-.01,-.15)]],.013,D,sk)
        tube([bez((x*.03,0,.09),(x*.075,0,.1),(x*.08,0,.03),(x*.07,0,.0),6)],.015,D,y)
    ball(.049,(0,.008,.073),D,y,(1,.95,1)); tube([[(-.014,-.044,.05),(0,-.046,.046),(.014,-.044,.05)]],.003,D,mat('btn'))
    return D
def area(loc,to,e,col,size=1,name='L'):
    l=bpy.data.lights.new(name,'AREA'); l.energy=e; l.color=col; l.size=size; o=bpy.data.objects.new(name,l); link(o); o.location=loc
    o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
def point(loc,e,col,r=.05,name='P'):
    l=bpy.data.lights.new(name,'POINT'); l.energy=e;l.color=col;l.shadow_soft_size=r;o=bpy.data.objects.new(name,l);link(o);o.location=loc;return o
def look(cam,loc,to,lens=35,roll=0):
    cam.location=loc; q=(V(to)-V(loc)).to_track_quat('-Z','Y'); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=q@Euler((0,0,rad(roll))).to_quaternion(); cam.data.lens=lens
def setup(w=540,h=960,spp=8,threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_denoising=True; c.max_bounces=1; c.diffuse_bounces=1; c.use_light_tree=False; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'; c.glossy_bounces=1; c.transmission_bounces=0; c.transparent_max_bounces=6; c.use_adaptive_sampling=False; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; c.blur_glossy=1
    s.render.use_persistent_data=True; s.render.resolution_x=w; s.render.resolution_y=h; s.render.image_settings.file_format='PNG'; s.render.image_settings.compression=30
    if threads: s.render.threads_mode='FIXED'; s.render.threads=threads
    s.view_settings.view_transform='AgX'; 
    try: s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.05,.08,.18,1); W.node_tree.nodes['Background'].inputs[1].default_value=.35
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); link(cam); s.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36
    return s,cam
