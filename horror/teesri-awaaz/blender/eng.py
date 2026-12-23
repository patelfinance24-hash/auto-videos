import bpy,json,math,random,os,numpy as np
from math import sin,cos,pi,radians as rad,exp
from mathutils import Vector as V,Matrix,Euler,noise
B='/tmp/claude-0/s/612931396647/scratchpad/'; PH=B+'ph/a/'; F=B+'film2/'
bpy.ops.wm.read_factory_settings(use_empty=True); SC=bpy.context.scene
FOG=dict(col=(.010,.017,.026),D=16.)
FS=2.6 # deeper focus: whole face sharp
def link(o): SC.collection.objects.link(o); return o
def ss(a,b,x): x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
def nz(t,s,f=1): return noise.noise(V((t*f,s*7.31,s*1.7)))
# ---------- materials
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=None,es=1,coat=0,alpha=1,trans=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Coat Weight'].default_value=coat; p.inputs['Alpha'].default_value=alpha; p.inputs['Transmission Weight'].default_value=trans
    if emit: p.inputs['Emission Color'].default_value=(*emit,1); p.inputs['Emission Strength'].default_value=es
    return m
def texmat(name,k,scale,val=1,rough=0,bump=1,tint=(1,1,1)):
    d=PH+k+'/textures/'; d=d if os.path.isdir(d) else PH+k+'/'; fs=os.listdir(d); f=lambda *q:next((d+x for x in fs if any(s in x.lower() for s in q)),None)
    m=mat(name); n,l=m.node_tree.nodes,m.node_tree.links; p=n['Principled BSDF']; c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; l.new(c.outputs['Object'],mp.inputs[0])
    def T(path,cs):
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path,check_existing=True); t.image.colorspace_settings.name=cs; t.projection='BOX'; t.projection_blend=.2; l.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; l.new(T(f('diff'),'sRGB'),x.inputs[6]); x.inputs[7].default_value=(*[val*q for q in tint],1); l.new(x.outputs[2],p.inputs['Base Color'])
    a=f('rough','_arm')
    if a:
        o=T(a,'Non-Color')
        if 'rough' not in os.path.basename(a).lower(): s=n.new('ShaderNodeSeparateColor'); l.new(o,s.inputs[0]); o=s.outputs[1]
        q=n.new('ShaderNodeMath'); q.operation='ADD'; q.use_clamp=True; q.inputs[1].default_value=rough; l.new(o,q.inputs[0]); l.new(q.outputs[0],p.inputs['Roughness'])
    g=f('nor')
    if g: nm=n.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=bump; l.new(T(g,'Non-Color'),nm.inputs[1]); l.new(nm.outputs[0],p.inputs['Normal'])
    return m
def fog_all():
    if 'fogg' not in bpy.data.node_groups:
        g=bpy.data.node_groups.new('fogg','ShaderNodeTree'); g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader'); n,l=g.nodes,g.links; i=n.new('NodeGroupInput'); o=n.new('NodeGroupOutput'); lp=n.new('ShaderNodeLightPath'); cd=n.new('ShaderNodeCameraData')
        a=n.new('ShaderNodeMath'); a.operation='DIVIDE'; a.inputs[1].default_value=-FOG['D']; l.new(cd.outputs['View Distance'],a.inputs[0]); e=n.new('ShaderNodeMath'); e.operation='EXPONENT'; l.new(a.outputs[0],e.inputs[0]); s=n.new('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1; l.new(e.outputs[0],s.inputs[1]); k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; l.new(s.outputs[0],k.inputs[0]); l.new(lp.outputs['Is Camera Ray'],k.inputs[1])
        em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=(*FOG['col'],1); mx=n.new('ShaderNodeMixShader'); l.new(k.outputs[0],mx.inputs[0]); l.new(i.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    for m in bpy.data.materials:
        if m.get('nofog') or m.get('fogged') or not m.node_tree: continue
        for o in [x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL']:
            if not o.inputs[0].links: continue
            L=o.inputs[0].links[0]; s=L.from_socket; n=m.node_tree.nodes
            # keep cut-out leaves see-through: fog goes before the alpha
            pr=L.from_node; al=None
            if pr.type=='BSDF_PRINCIPLED' and pr.inputs['Alpha'].links: al=pr.inputs['Alpha'].links[0].from_socket; m.node_tree.links.remove(pr.inputs['Alpha'].links[0]); pr.inputs['Alpha'].default_value=1
            g=n.new('ShaderNodeGroup'); g.node_tree=bpy.data.node_groups['fogg']; m.node_tree.links.new(s,g.inputs[0]); r=g.outputs[0]
            if al: tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); m.node_tree.links.new(al,mx.inputs[0]); m.node_tree.links.new(tr.outputs[0],mx.inputs[1]); m.node_tree.links.new(r,mx.inputs[2]); r=mx.outputs[0]
            m.node_tree.links.new(r,o.inputs[0])
        m['fogged']=1
def glow(name,col,s,cone=False):
    """additive light haze"""
    m=bpy.data.materials.new(name); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); a=n.new('ShaderNodeAddShader'); t=n.new('ShaderNodeBsdfTransparent'); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); c=n.new('ShaderNodeTexCoord'); lp=n.new('ShaderNodeLightPath'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'
    if cone:
        lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; f=n.new('ShaderNodeMath'); f.operation='SUBTRACT'; f.inputs[0].default_value=1; l.new(lw.outputs['Facing'],f.inputs[1]); p=n.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=3; l.new(f.outputs[0],p.inputs[0]); sp=n.new('ShaderNodeSeparateXYZ'); l.new(c.outputs['Object'],sp.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-1; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; l.new(sp.outputs[2],mr.inputs[0]); q=n.new('ShaderNodeMath'); q.operation='POWER'; q.inputs[1].default_value=2.2; l.new(mr.outputs[0],q.inputs[0]); k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; l.new(p.outputs[0],k.inputs[0]); l.new(q.outputs[0],k.inputs[1]); v=k.outputs[0]
    else:
        ln=n.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; l.new(c.outputs['Object'],ln.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=1; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; l.new(ln.outputs['Value'],mr.inputs[0]); q=n.new('ShaderNodeMath'); q.operation='POWER'; q.inputs[1].default_value=6; l.new(mr.outputs[0],q.inputs[0]); v=q.outputs[0]
    mu.inputs[1].default_value=s; l.new(v,mu.inputs[0]); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; l.new(mu.outputs[0],m2.inputs[0]); l.new(lp.outputs['Is Camera Ray'],m2.inputs[1]); l.new(m2.outputs[0],e.inputs[1]); l.new(t.outputs[0],a.inputs[0]); l.new(e.outputs[0],a.inputs[1]); l.new(a.outputs[0],o.inputs[0]); m['nofog']=1; return m
def mesh(name,v,f,m=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=link(bpy.data.objects.new(name,me)); me.materials.append(m) if m else 0
    if smooth: [setattr(p,'use_smooth',True) for p in me.polygons]
    return o
def halo(p,r,col,s): 
    o=mesh('halo',[(r*cos(a/24*2*pi)/r,r*sin(a/24*2*pi)/r,0) for a in range(24)],[tuple(range(24))],glow('halo',col,s)); o.scale=(r,)*3; o.location=p; o['face']=1; return o
def beam(p,d,L,r,col,s):
    N=40; v=[(.04*cos(i/N*2*pi)*L/r,.04*sin(i/N*2*pi)*L/r,0) for i in range(N)]+[(cos(i/N*2*pi),sin(i/N*2*pi),-1) for i in range(N)]; o=mesh('beam',v,[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)],glow('beam',col,s,True),True); o.scale=(r,r,L); o.location=p; o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler(); return o
# ---------- lights / camera
def area(p,to,e,s,col,name='A'):
    d=bpy.data.lights.new(name,'AREA'); d.energy=e; d.size=s; d.color=col; o=link(bpy.data.objects.new(name,d)); o.location=p; o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); return o
def spot(p,to,e,ang,col,blend=.6,size=.05):
    d=bpy.data.lights.new('S','SPOT'); d.energy=e; d.spot_size=rad(ang); d.spot_blend=blend; d.color=col; d.shadow_soft_size=size; o=link(bpy.data.objects.new('S',d)); o.location=p; o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); return o
CAM=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); SC.camera=CAM; CAM.data.clip_end=300
def cam(p,to,lens=50,fs=2.8,focus=None,shake=0,t=0,roll=0):
    p=V(p)+V((nz(t,1,.5),nz(t,2,.5),nz(t,3,.5)))*shake; to=V(to)+V((nz(t,4,.45),0,nz(t,5,.45)))*shake*1.5; CAM.location=p; CAM.rotation_euler=((to-p).to_track_quat('-Z','Y')@Euler((0,0,rad(roll))).to_quaternion()).to_euler(); d=CAM.data; d.lens=lens; d.sensor_fit='VERTICAL'; d.sensor_height=36; d.dof.use_dof=False; d.dof.aperture_fstop=fs*FS; d.dof.focus_distance=focus or (to-p).length
    for o in SC.objects:
        if o.get('face'): o.rotation_euler=(p-o.location).to_track_quat('Z','Y').to_euler()
def reface():
    for o in SC.objects: # glows moved after the camera was set must still face it
        if o.get('face'): o.rotation_euler=(CAM.location-o.location).to_track_quat('Z','Y').to_euler()
# ---------- assets
def gltf(k):
    old=set(SC.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}{k}/{k}.gltf'); n=[o for o in SC.objects if o not in old]; bpy.context.view_layer.update()
    for o in n:
        if o.type=='MESH' and not o.parent: o.location=(0,0,0)
        o.hide_render=True
    return [o for o in n if o.type=='MESH']
def inst(o,p,s=1,rz=0,rx=0,ry=0):
    q=link(bpy.data.objects.new(o.name+'_i',o.data)); q.rotation_mode='XYZ'; q.matrix_world=Matrix.Translation(p)@Euler((rx,ry,rz)).to_matrix().to_4x4()@Matrix.Scale(s,4)@o.matrix_world.to_3x3().to_4x4(); return q
def tame(val=.6,sat=.8,names=()):
    for m in bpy.data.materials:
        if any(x in m.name for x in names) and m.node_tree and not m.get('tamed'):
            for p in [x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED']:
                b=p.inputs['Base Color']
                if b.links: s=b.links[0].from_socket; h=m.node_tree.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; m.node_tree.links.new(s,h.inputs['Color']); m.node_tree.links.new(h.outputs[0],b)
            m['tamed']=1
def forest(seed=4,clear=5.2,trees=True):
    r=random.Random(seed); N=70; v=[];f=[]
    def gz(x,y): a=max(0,abs(x)-2.7); return .10*min(1,a/1.5)*(noise.noise(V((x*.5,y*.5,0)))+.3)+.05*min(1,a)*noise.noise(V((x*2,y*2,3)))+max(0,a-2)*.05
    for j in range(N+1):
        for i in range(N+1): x=(i/N-.5)*56; y=(j/N-.5)*80; v.append((x,y,gz(x,y)-.02))
    f=[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(N) for i in range(N)]; mesh('ground',v,f,texmat('leaves','forest_leaves_02',.45,.55),True)
    rv=[];M=160
    for j in range(M+1):
        y=(j/M-.5)*80
        for i in range(13): x=(i/12-.5)*2*(2.75+.35*noise.noise(V((i>6,y*.9,1)))+.12*noise.noise(V((i>6,y*4,1)))); rv.append((x,y,.028-.03*(x/3)**2))
    mesh('road',rv,[(j*13+i,j*13+i+1,(j+1)*13+i+1,(j+1)*13+i) for j in range(M) for i in range(12)],texmat('road','worn_asphalt',.4,.55,-.28),True)
    if not trees: return
    T=gltf('jacaranda_tree')[0]; D=gltf('dead_quiver_trunk')[0]; sh=gltf('shrub_02')+gltf('shrub_04'); fe=gltf('fern_02')+gltf('nettle_plant'); log=gltf('dead_tree_trunk')[0]; tame(.55,.7,('jacaranda','shrub','fern','nettle','quiver'))
    P=[]
    for y in range(-34,38,4):
        for s in(-1,1):
            for k in range(2):
                x=s*(clear+k*6+r.random()*2.2); yy=y+r.uniform(-1.6,1.6)
                P.append((x,yy)); inst(T,(x,yy,gz(x,yy)-.1),r.uniform(.55,.95),r.random()*6.3,rad(r.uniform(-4,4)))
    for _ in range(420):
        s=r.choice((-1,1)); x=s*(3.0+abs(r.gauss(0,1))*2.6); y=r.uniform(-18,22); o=r.choice(sh if r.random()<.45 else fe); k=r.uniform(.7,1.5)*(1.0 if o in sh or 'fern' in o.name else 2.6); inst(o,(x,y,gz(x,y)-.02),k,r.random()*6.3)
    inst(log,(-3.7,1.2,.1),1,1.1); inst(log,(4.2,-4,.1),1.1,.5)
def car(y0=2.0,on=True,blink=True):
    """an ordinary dark hatchback; front end faces -Y"""
    g=[]; paint=mat('paint',(.035,.008,.010),.28,.5,coat=1); blk=mat('blkp',(.010,.010,.011),.5); gls=mat('gls',(.006,.008,.010),.04,0,coat=1); chrome=mat('chr',(.10,.10,.105),.32,1); rub=mat('rub',(.012,.012,.012),.85)
    def prof(name,pts,wf,m,bev=.05,sub=1):
        n=len(pts); W=[wf(y,z) for y,z in pts]; v=[(-w,y,z) for (y,z),w in zip(pts,W)]+[(0,y,z) for y,z in pts]+[(w,y,z) for (y,z),w in zip(pts,W)]; f=[tuple(range(n-1,-1,-1)),tuple(range(2*n,3*n))]+[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in(0,1) for i in range(n)]
        o=mesh(name,v,f,m,True); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=rad(25); w=o.modifiers.new('w','WEIGHTED_NORMAL'); g.append(o); return o
    body=[(0,.32),(-.03,.50),(.02,.72),(.10,.80),(1.02,.96),(3.5,.98),(3.72,.90),(3.78,.45),(3.7,.25),(.12,.22)]
    prof('body',body,lambda y,z:.80+.04*ss(0,.5,y)-(.05 if z<.3 else 0),paint,.07)
    prof('cabin',[(.95,.93),(1.62,1.40),(2.0,1.47),(2.9,1.47),(3.45,1.34),(3.66,.95)],lambda y,z:.76-.20*max(0,(z-.95)/.5),gls,.05)
    prof('roof',[(1.60,1.405),(2.0,1.485),(2.9,1.485),(3.42,1.36),(3.42,1.33),(2.9,1.455),(2.0,1.455),(1.62,1.38)],lambda y,z:.575,paint,.012)
    for s in(-1,1):
        for (a,b) in(((.97,.95),(1.62,1.41)),((3.62,.96),(3.42,1.35))):
            p=V((s*.755,a[0],a[1])); q=V((s*.565,b[0],b[1])); d=(q-p); bpy.ops.mesh.primitive_cube_add(size=1,location=(p+q)/2); o=bpy.context.object; o.scale=(.05,.06,d.length); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(paint); g.append(o)
        for y in(.72,3.05):
            bpy.ops.mesh.primitive_cylinder_add(radius=.36,depth=.10,location=(s*.80,y,.33),rotation=(0,pi/2,0),vertices=40); o=bpy.context.object; o.data.materials.append(blk); g.append(o)
            bpy.ops.mesh.primitive_torus_add(major_radius=.235,minor_radius=.075,location=(s*.80,y,.30),rotation=(0,pi/2,0),major_segments=40); o=bpy.context.object; o.data.materials.append(rub); g.append(o); bpy.ops.mesh.primitive_cylinder_add(radius=.19,depth=.10,location=(s*.80,y,.30),rotation=(0,pi/2,0)); o=bpy.context.object; o.data.materials.append(chrome); g.append(o)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(s*.60,.015,.655)); o=bpy.context.object; o.scale=(.16,.07,.075); bpy.ops.object.shade_smooth(); o.data.materials.append(mat('lamp',(.9,.9,.9),.1,emit=(1,.86,.62),es=26 if on else 0)); g.append(o)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(s*.775,.055,.655)); o=bpy.context.object; o.scale=(.05,.07,.055); am=mat('amber%d'%s,(.5,.18,.02),.2,emit=(1,.33,.03),es=0); o.data.materials.append(am); g.append(o)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(s*.90,1.12,1.0)); o=bpy.context.object; o.scale=(.10,.05,.07); o.data.materials.append(paint); g.append(o)
    for z in(.60,.655,.71): 
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.035,z)); o=bpy.context.object; o.scale=(.70,.03,.014); o.data.materials.append(chrome); g.append(o)
    for (z,h,w) in((.655,.15,.80),(.36,.10,1.0)): bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.015,z)); o=bpy.context.object; o.scale=(w,.03,h); o.data.materials.append(blk); g.append(o)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.05,.47)); o=bpy.context.object; o.scale=(.40,.015,.095); o.data.materials.append(mat('plate',(.30,.30,.28),.5)); g.append(o)
    c=bpy.data.curves.new('no','FONT'); c.body='UK 00 AA 1313'; c.size=.062; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.001; o=link(bpy.data.objects.new('no',c)); o.location=(0,-.060,.47); o.rotation_euler=(pi/2,0,0); c.materials.append(blk); g.append(o)
    for o in g: o.location.y+=y0
    if on:
        for s in(-1,1): spot((s*.6,y0-.08,.67),(s*.7,y0-12,.25),1500,62,(1,.84,.60),.8,.07); halo((s*.6,y0-.10,.66),.95,(1,.80,.52),2.6); beam((s*.6,y0-.1,.66),(s*.04,-1,-.02),9,1.7,(1,.82,.56),.05)
    return g
# ---------- characters
VIS={'क':'kk','ख':'kk','ग':'kk','घ':'kk','ह':'aa','च':'CH','छ':'CH','ज':'CH','झ':'CH','ट':'DD','ठ':'DD','ड':'DD','ढ':'DD','ड़':'RR','त':'DD','थ':'TH','द':'DD','ध':'TH','न':'nn','ण':'nn','प':'PP','फ':'FF','ब':'PP','भ':'PP','म':'PP','य':'I','र':'RR','ल':'nn','व':'FF','श':'CH','ष':'CH','स':'SS'}
VOW={'ा':'aa','ि':'I','ी':'I','ु':'U','ू':'U','े':'E','ै':'E','ो':'O','ौ':'O','अ':'aa','आ':'aa','इ':'I','ई':'I','उ':'U','ऊ':'U','ए':'E','ऐ':'E','ओ':'O','औ':'O'}
def visemes(words):
    out=[]
    for w,a,b in words:
        q=[]; cs=[c for c in w if c in VIS or c in VOW or c=='्']
        for i,c in enumerate(cs):
            if c in VOW: q.append((VOW[c],2.4))
            elif c in VIS:
                q.append((VIS[c],1.0)); n=cs[i+1] if i+1<len(cs) else None
                if n and n!='्' and n not in VOW: q.append(('aa',1.1))
        T=sum(x for _,x in q) or 1; t=a
        for v,x in q: d=(b-a)*x/T; out.append((v,t,t+d)); t+=d
    return out
WORDS=json.load(open(F+'words.json')); ENV=json.load(open(F+'env.json'))
HAIRW=1.9
class Char:
    def __init__(s,who,scale=1):
        with bpy.data.libraries.load(F+who+'.blend') as (a,b): b.objects=list(a.objects)
        s.who=who; s.obs=[o for o in b.objects if o]; [link(o) for o in s.obs]; s.rig=next(o for o in s.obs if o.get('role')=='rig'); s.body=next(o for o in s.obs if o.get('role')=='body'); bpy.context.view_layer.update()
        if who=='naina': # saree falls to the ground
            lo=next(o for o in s.obs if o.name.startswith('naina.lower')); mw=lo.matrix_world; mi=mw.inverted(); z0=min((mw@v.co).z for v in lo.data.vertices)
            for v in lo.data.vertices:
                p=mw@v.co; q=max(0,1-(p.z-z0)/.5); p.z-=(z0-.012)*q*q*(3-2*q); p.y-=.13*q**1.6*max(0,min(1,(.06-p.y)/.10)); p.x*=1+.10*q*q; v.co=mi@p
        s.K={}
        for o in s.obs:
            k=getattr(o.data,'shape_keys',None)
            for q in (k.key_blocks if k else []): s.K.setdefault(q.name,[]).append(q)
        s.base={n:q[0].value for n,q in s.K.items() if n.startswith('viseme') or n[0].islower() and '-' not in n and 'macro' not in n and any(n.startswith(p) for p in('brow','eye','jaw','mouth','cheek','nose','tongue'))}
        s.P0={b.name:b.matrix_basis.to_quaternion() for b in s.rig.pose.bones}; s.bind={b.name:(b.matrix.copy()) for b in s.rig.pose.bones}
        s.hair=next((o for o in s.obs if o.name.startswith(who+'_hair')),None)
        # strands about one pixel wide: crisp at few samples
        for o in s.obs:
            if o.type=='CURVES':
                c=o.data; bd='beard' in o.name; nc=len(c.curves)
                if not bd: c.remove_curves(indices=[i for i in range(nc) if i%5 in(1,3)])
                a=c.attributes['radius']; r=np.zeros(len(c.points),np.float32); a.data.foreach_get('value',r); a.data.foreach_set('value',r*(HAIRW if not bd else 1.35)); c.update_tag()
        if s.hair and who!='kabir':
            c=s.hair.data; n=len(c.points); s.H=np.zeros(n*3,np.float32); c.attributes['position'].data.foreach_get('vector',s.H); s.H=np.c_[s.H.reshape(-1,3),np.ones(n)]; z0=s.rig.data.bones['head'].head_local.z; q=np.clip((z0+.03-s.H[:,2])/.20,0,1); s.hw=q*q*(3-2*q); s.hair.parent=None; s.hair.parent=s.rig; s.hair.matrix_parent_inverse=Matrix.Identity(4); s.hair.matrix_basis=Matrix.Identity(4)
        s.lines=[]; s.seed=sum(map(ord,who)); r=random.Random(s.seed); s.bl=[]; t=r.uniform(.6,2)
        while t<40: s.bl.append(t); t+=r.uniform(1.8,4.2)
        s.reset()
    def say(s,k,at): s.lines.append((visemes(WORDS[k]),at,ENV[k])); return s
    def place(s,x,y,rz,z=0): s.rig.location=(x,y,z); s.rig.rotation_mode='XYZ'; s.rig.rotation_euler=(0,0,rad(rz))
    def reset(s): s.R={}; s.X={}; s.gaze=(0,0); s.blinks=True; s.wind=.004; s.life=1
    def p(s,b,rx=0,ry=0,rz=0): a=s.R.setdefault(b,[0,0,0]); a[0]+=rx; a[1]+=ry; a[2]+=rz; return s
    def x(s,**k):
        for a,v in k.items(): s.X[a]=s.X.get(a,0)+v
        return s
    def head(s,rx=0,ry=0,rz=0): s.p('neck01',rx*.3,ry*.3,rz*.3); s.p('neck02',rx*.2,ry*.2,rz*.2); s.p('head',rx*.5,ry*.5,rz*.5); return s
    def ap(s,t):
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
        if hasattr(s,'H'):
            f=lambda b:np.array(s.rig.pose.bones[b].matrix@s.bind[b].inverted())
            A=s.H@f('head').T; C=s.H@f('spine01').T; q=A*(1-s.hw[:,None])+C*s.hw[:,None]; q=q[:,:3]; w=s.wind*s.hw; q[:,0]+=w*(np.sin(t*2.1+q[:,2]*9)+.6*np.sin(t*3.7+q[:,0]*40)); q[:,1]+=w*.7*np.sin(t*2.6+q[:,2]*7+1)
            s.hair.data.attributes['position'].data.foreach_set('vector',q.astype(np.float32).ravel()); s.hair.data.update_tag()
    def bone(s,b,tail=True): q=s.rig.pose.bones[b]; return s.rig.matrix_world@(q.tail if tail else q.head)
def setup(w,h,spp,exposure=.6,threads=2):
    r=SC.render; r.engine='CYCLES'; c=SC.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=20; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False; r.resolution_x=w; r.resolution_y=h; r.use_persistent_data=True; r.threads_mode='FIXED'; r.threads=threads; r.hair_type='STRIP'
    SC.view_settings.view_transform='AgX'; SC.view_settings.look='AgX - Medium High Contrast'; SC.view_settings.exposure=exposure; W=bpy.data.worlds.new('w'); SC.world=W; W.use_nodes=True; b=W.node_tree.nodes['Background']; b.inputs[0].default_value=(*FOG['col'],1); b.inputs[1].default_value=1

def fist(c,s,k=38):
    x=1 if s=='L' else -1
    for i in(2,3,4,5):
        for j in(1,2,3): c.p(f'finger{i}-{j}.{s}',0,k*x,0)
def hug(c,k=1,t=0):
    q=.8*sin(t*2*pi/3.4)
    for s,a in HUG.items():
        c.p('upperarm01.'+s,*a[:3]); c.p('lowerarm01.'+s,a[3]+q,a[4],a[5]); c.p('lowerarm02.'+s,0,a[6],0); c.p('wrist.'+s,*a[7:]); fist(c,s,14)
HUG=dict(R=[-2.4,9.3,13.3,-36.3,-46.6,68.3,4.0,41.9,-45.8,12.8],L=[9.8,-9.2,-34.4,-32.9,36.8,-40.8,23.9,48.5,26.8,-19.9])
import json as _j
MARG=1.35
def plate_cam(f): d=CAM.data; d.lens/=MARG; d.dof.use_dof=False; _j.dump(dict(m=[list(r) for r in CAM.matrix_world],lens=d.lens),open(f+'.json','w'))
def soft(f,b):
    im=bpy.data.images.load(f)
    if b:
        from scipy.ndimage import gaussian_filter
        w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4); a=gaussian_filter(np.minimum(a,4),(b,b,0)); im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
    return im
def backdrop(f,dist,w,h,gain=1,blur=0):
    q=_j.load(open(f+'.json')); M=Matrix(q['m']); hh=18/q['lens']*dist; hw=hh*w/h; EX=.4; hh*=1+2*EX; hw*=1+2*EX; o=mesh('backdrop',[M@V(p) for p in((-hw,-hh,-dist),(hw,-hh,-dist),(hw,hh,-dist),(-hw,hh,-dist))],[(0,1,2,3)]); uv=o.data.uv_layers.new(); 
    for i,p in enumerate(((-EX,-EX),(1+EX,-EX),(1+EX,1+EX),(-EX,1+EX))): uv.data[i].uv=p
    m=bpy.data.materials.new('bd'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); t=n.new('ShaderNodeTexImage'); t.image=soft(f,blur); t.extension='EXTEND'; t.image.colorspace_settings.name='Linear Rec.709'; e=n.new('ShaderNodeEmission'); e.inputs[1].default_value=gain; oo=n.new('ShaderNodeOutputMaterial'); l.new(t.outputs[0],e.inputs[0]); l.new(e.outputs[0],oo.inputs[0]); m['nofog']=1; o.data.materials.append(m)
    o.visible_diffuse=o.visible_glossy=o.visible_shadow=o.visible_transmission=False; return o
def night(): 
    """moonlit sky, lighter low down where the mist hangs"""
    n,l=SC.world.node_tree.nodes,SC.world.node_tree.links; b=n['Background']; c=n.new('ShaderNodeTexCoord'); s=n.new('ShaderNodeSeparateXYZ'); r=n.new('ShaderNodeValToRGB'); l.new(c.outputs['Generated'],s.inputs[0]); l.new(s.outputs[2],r.inputs[0]); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.050,.080,.112,1); e[1].position=.75; e[1].color=(.007,.013,.026,1); l.new(r.outputs[0],b.inputs[0])
