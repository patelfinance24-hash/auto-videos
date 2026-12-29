"""Builds one realistic, fully rigged human from code: body, face, skin, eyes, strand hair, beard, clothes, jewellery.
Used by build.py; a cast file only needs `from human import *`. Rest pose: standing at the origin, facing -Y, metres."""
import bpy,os,math,random,re,glob,numpy as np
from math import radians as rad,sin,cos,pi
from mathutils import Vector as V,Matrix,noise
from mathutils.bvhtree import BVHTree
HOME=os.environ.get('CHARBUILD_HOME') or os.path.expanduser('~/.cache/character-build'); D=HOME+'/data/'; TG=HOME+'/mpfb/data/targets/'
assert os.path.isdir(D+'skins'),'Assets not found in '+HOME+': run scripts/setup.sh first'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
from bl_ext.user_default.mpfb.services.faceservice import FaceService as F
SC=bpy.context.scene
def link(o): SC.collection.objects.link(o); return o
def nodes(m):
    m.use_nodes=True; return m.node_tree.nodes,m.node_tree.links
def principled(name,**k):
    m=bpy.data.materials.new(name); n,l=nodes(m); p=n.get('Principled BSDF') or n.new('ShaderNodeBsdfPrincipled')
    for a,v in k.items(): p.inputs[a.replace('_',' ')].default_value=v
    return m,n,l,p
def tex(n,path,cs='sRGB'):
    t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path,check_existing=True); t.image.colorspace_settings.name=cs; return t
def rest_attr(o,co=None):
    me=o.data; a=me.attributes.get('rest') or me.attributes.new('rest','FLOAT_VECTOR','POINT'); q=np.zeros(len(me.vertices)*3,dtype=np.float32)
    if co is None: me.vertices.foreach_get('co',q)
    else: q[:]=np.asarray(co,dtype=np.float32).ravel()
    a.data.foreach_set('vector',q)
class RC:
    def __init__(s,n): t=n.new('ShaderNodeAttribute'); t.attribute_name='rest'; s.outputs={'Object':t.outputs['Vector']}
def skin_mat(name,skin,tint=(1,1,1),sat=1,val=1,sss=.12,rough=.5,wrinkle=.25,pore=.12,veins=0,dirt=0,spots=()):
    d=D+'skins/'+skin+'/'; t=open(d+skin+'.mhmat').read(); f=d+re.search(r'diffuseTexture\s+(\S.*)',t).group(1).strip()
    m,n,l,p=principled(name,Roughness=rough); im=tex(n,f); hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=val; l.new(im.outputs[0],hs.inputs['Color'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l.new(hs.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*tint,1); col=mx.outputs[2]
    co=RC(n)
    # blotchy natural colour variation
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=22; nz.inputs['Detail'].default_value=6; l.new(co.outputs['Object'],nz.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.86,.80,.78,1) if not dirt else (.35,.33,.36,1); r.color_ramp.elements[1].color=(1.06,1.02,1,1); r.color_ramp.elements[0].position=.33; r.color_ramp.elements[1].position=.62; l.new(nz.outputs[0],r.inputs[0])
    m2=n.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs[0].default_value=.55 if not dirt else dirt; l.new(col,m2.inputs[6]); l.new(r.outputs[0],m2.inputs[7]); col=m2.outputs[2]
    if veins:
        vo=n.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=30; w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=18; a=n.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; l.new(co.outputs['Object'],w.inputs['Vector']); l.new(w.outputs[1],a.inputs[0]); a.inputs[1].default_value=(.06,)*3; l.new(co.outputs['Object'],a.inputs[2]); l.new(a.outputs[0],vo.inputs['Vector'])
        vr=n.new('ShaderNodeValToRGB'); vr.color_ramp.elements[0].color=(.16,.14,.24,1); vr.color_ramp.elements[1].color=(1,1,1,1); vr.color_ramp.elements[1].position=.055; l.new(vo.outputs[0],vr.inputs[0])
        m3=n.new('ShaderNodeMix'); m3.data_type='RGBA'; m3.blend_type='MULTIPLY'; m3.inputs[0].default_value=veins; l.new(col,m3.inputs[6]); l.new(vr.outputs[0],m3.inputs[7]); col=m3.outputs[2]
    for (c,rad_,dark) in spots:
        ds=n.new('ShaderNodeVectorMath'); ds.operation='DISTANCE'; l.new(co.outputs['Object'],ds.inputs[0]); ds.inputs[1].default_value=c; mr=n.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=rad_*.35; mr.inputs[2].default_value=rad_; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; l.new(ds.outputs['Value'],mr.inputs[0]); q=n.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='MULTIPLY'; l.new(mr.outputs[0],q.inputs[0]); l.new(col,q.inputs[6]); q.inputs[7].default_value=(*dark,1); col=q.outputs[2]
    l.new(col,p.inputs['Base Color'])
    p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(1,.35,.2); p.inputs['Subsurface Scale'].default_value=.008; p.inputs['Specular IOR Level'].default_value=.42
    # wrinkles from the photo texture + fine pores
    bw=n.new('ShaderNodeRGBToBW'); l.new(im.outputs[0],bw.inputs[0]); b1=n.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=wrinkle; b1.inputs['Distance'].default_value=.004; l.new(bw.outputs[0],b1.inputs['Height'])
    pn=n.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value=900; pn.inputs['Detail'].default_value=2; l.new(co.outputs['Object'],pn.inputs['Vector']); b2=n.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=pore; b2.inputs['Distance'].default_value=.0006; l.new(pn.outputs[0],b2.inputs['Height']); l.new(b1.outputs[0],b2.inputs['Normal']); l.new(b2.outputs[0],p.inputs['Normal'])
    rm=n.new('ShaderNodeMapRange'); rm.inputs[3].default_value=rough-.1; rm.inputs[4].default_value=rough+.12; l.new(nz.outputs[0],rm.inputs[0]); l.new(rm.outputs[0],p.inputs['Roughness'])
    return m
def hair_mat(name,mel=.95,red=.2,rough=.32,tint=(1,1,1),col=None):
    """mel 1 = black .. .6 brown .. .3 blond .. .09 white. col=(r,g,b) sets the colour directly: use it for grey"""
    m=bpy.data.materials.new(name); n,l=nodes(m); n.clear(); o=n.new('ShaderNodeOutputMaterial'); h=n.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR' if col else 'MELANIN'
    if col: h.inputs['Color'].default_value=(*col,1)
    else: h.inputs['Melanin'].default_value=mel; h.inputs['Melanin Redness'].default_value=red; h.inputs['Tint'].default_value=(*tint,1); h.inputs['Random Color'].default_value=.25
    h.inputs['Roughness'].default_value=rough; h.inputs['Radial Roughness'].default_value=.4
    l.new(h.outputs[0],o.inputs[0]); return m
def cloth_mat(name,col,rough=.85,scale=900,bump=.25,sheen=.3,border=None,noisec=.25,stripes=None,uv=False):
    m,n,l,p=principled(name,Roughness=rough,Sheen_Weight=sheen); co=RC(n); c=co.outputs['Object']
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=14; nz.inputs['Detail'].default_value=8; l.new(c,nz.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[x*(1-noisec*1.6) for x in col],1); r.color_ramp.elements[1].color=(*[min(1,x*(1+noisec)) for x in col],1); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7; l.new(nz.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs['Base Color'])
    w=[]
    for ax in 'XZ':
        q=n.new('ShaderNodeTexWave'); q.bands_direction=ax; q.inputs['Scale'].default_value=scale/3; q.inputs['Distortion'].default_value=1; l.new(c,q.inputs['Vector']); w.append(q)
    a=n.new('ShaderNodeMath'); a.operation='MAXIMUM'; l.new(w[0].outputs[1],a.inputs[0]); l.new(w[1].outputs[1],a.inputs[1]); b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.0006; l.new(a.outputs[0],b.inputs['Height'])
    n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=9; n2.inputs['Detail'].default_value=3; n2.inputs['Distortion'].default_value=1.2; l.new(c,n2.inputs['Vector']); b0=n.new('ShaderNodeBump'); b0.inputs['Strength'].default_value=.5; b0.inputs['Distance'].default_value=.012; l.new(n2.outputs[0],b0.inputs['Height']); l.new(b0.outputs[0],b.inputs['Normal']); l.new(b.outputs[0],p.inputs['Normal'])
    at=n.new('ShaderNodeAttribute'); at.attribute_name='hem'; e=at.outputs['Fac']
    def mr(a_,b_,c_,d_,src):
        q=n.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; [setattr(q.inputs[i+1],'default_value',v) for i,v in enumerate((a_,b_,c_,d_))]; l.new(src,q.inputs[0]); return q.outputs[0]
    f=mr(.0115,.0135,1,0,e); z=n.new('ShaderNodeMath'); z.operation='MULTIPLY'; l.new(f,z.inputs[0]); g0=n.new('ShaderNodeMath'); g0.operation='GREATER_THAN'; g0.inputs[1].default_value=.0005; l.new(e,g0.inputs[0]); l.new(g0.outputs[0],z.inputs[1])
    bh=n.new('ShaderNodeBump'); bh.inputs['Strength'].default_value=.8; bh.inputs['Distance'].default_value=.0016; l.new(z.outputs[0],bh.inputs['Height']); l.new(b.outputs[0],bh.inputs['Normal']); l.new(bh.outputs[0],p.inputs['Normal'])
    m['col']=list(col); return m
def ev(o):
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); M=o.matrix_world
    v=[M@x.co for x in me.vertices]; f=[tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); return v,f
def bvh(obs):
    v=[];f=[]
    for o in obs:
        a,b=ev(o); k=len(v); v+=a; f+=[tuple(i+k for i in p) for p in b]
    return BVHTree.FromPolygons(v,f)
class Hum: pass
def human(name,macro,race,skin,targets=(),eyes='brown',brow='eyebrow006',skin_kw={},lash='eyelashes02',eyemat=None):
    h=Hum(); h.name=name; m=T.get_default_macro_info_dict(); m.update(macro); m['race']=dict(zip(('asian','caucasian','african'),race))
    b=H.create_human(macro_detail_dict=m); b.name=name; h.b=b
    for t,w in targets:
        d,f=t.split('/'); fs=[f] if not f.startswith('*') else ['l-'+f[1:],'r-'+f[1:]]
        for x in fs: T.load_target(b,TG+d+'/'+x+'.target.gz',weight=w,name=x)
    h.rig=H.add_builtin_rig(b,'default') or [o for o in bpy.data.objects if o.type=='ARMATURE'][-1]
    h.skin=skin_mat(name+'_skin',skin,**skin_kw)
    b.data.materials.clear(); b.data.materials.append(h.skin); [setattr(p,'material_index',0) for p in b.data.polygons]
    h.parts={}
    for k,p in(('Eyes','eyes/high-poly/high-poly.mhclo'),('Eyebrows',f'eyebrows/{brow}/{brow}.mhclo'),('Eyelashes',f'eyelashes/{lash}/{lash}.mhclo'),('Teeth','teeth/teeth_base/teeth_base.mhclo'),('Tongue','tongue/tongue01/tongue01.mhclo')):
        h.parts[k]=H.add_mhclo_asset(D+p,b,asset_type=k,subdiv_levels=1)
    F.load_targets(b,load_microsoft_visemes=False,load_meta_visemes=True,load_arkit_faceunits=True); F.interpolate_targets(b)
    e=h.parts['Eyes']; em,n,l,p=principled(name+'_eye',Roughness=.05); t=tex(n,D+f'eyes/materials/{eyes}_eye.png'); hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=.72; hs.inputs['Saturation'].default_value=.95; l.new(t.outputs[0],hs.inputs['Color']); l.new(hs.outputs[0],p.inputs['Base Color']); l.new(t.outputs[1],p.inputs['Alpha']); p.inputs['Coat Weight'].default_value=1; p.inputs['Coat Roughness'].default_value=.02
    if eyemat: eyemat(em,n,l,p,hs)
    e.data.materials.clear(); e.data.materials.append(em); h.eyemat=em
    s=b.modifiers.new('sub','SUBSURF'); s.levels=0; s.render_levels=1; h.nz=h.rig.data.bones['head'].head_local.z; rest_attr(b,morph(b)); return h
def pose(h,bone,rx=0,ry=0,rz=0):
    """rotate about world-ish axes, given in rest space"""
    pb=h.rig.pose.bones[bone]; pb.rotation_mode='QUATERNION'; R=(Matrix.Rotation(rad(rz),3,'Z')@Matrix.Rotation(rad(ry),3,'Y')@Matrix.Rotation(rad(rx),3,'X')); B=pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion=(B.inverted()@R@B).to_quaternion()
def arms_down(h,a=38,fwd=4):
    for s,x in(('L',1),('R',-1)): pose(h,'clavicle.'+s,ry=a*.10*x); pose(h,'shoulder01.'+s,ry=a*.38*x); pose(h,'upperarm01.'+s,ry=a*.45*x,rx=-fwd); pose(h,'upperarm02.'+s,ry=a*.12*x); pose(h,'lowerarm01.'+s,rx=-12)
    bpy.context.view_layer.update()
def keys(h,**k):
    for a,v in k.items():
        for n in ([a] if a in h.b.data.shape_keys.key_blocks else [a+'Left',a+'Right']):
            h.b.data.shape_keys.key_blocks[n].value=v
            for o in h.parts.values():
                if o and getattr(o.data,'shape_keys',None) and n in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[n].value=v
def morph(b):
    kb=b.data.shape_keys; n=len(b.data.vertices); base=np.zeros(n*3); kb.key_blocks[0].data.foreach_get('co',base); out=base.copy()
    for k in kb.key_blocks[1:]:
        if k.value: t=np.zeros(n*3); k.data.foreach_get('co',t); out+=k.value*(t-base)
    return out.reshape(-1,3)
def hem_attr(o):
    me=o.data; c={}
    for p in me.polygons:
        for k in p.edge_keys: c[k]=c.get(k,0)+1
    B=[(me.vertices[a].co+me.vertices[b].co)/2 for (a,b),n in c.items() if n==1]+[me.vertices[a].co for (a,b),n in c.items() if n==1]
    kd=__import__('mathutils').kdtree.KDTree(max(1,len(B))); [kd.insert(p,i) for i,p in enumerate(B)]; kd.balance()
    a=me.attributes.new('hem','FLOAT','POINT'); a.data.foreach_set('value',[(kd.find(v.co)[2] if B else 1)+1e-3 for v in me.vertices])
def clothes(h,name,k,tint=(1,1,1),rough=.8,weave=2600,bump=.35,val=1,sat=1,nor=1,over=None):
    """library clothing fitted to the body, with its photo textures plus a fine weave. over='pants': worn on top of that part"""
    d=D+f'clothes/{k}/'; o=H.add_mhclo_asset(d+k+'.mhclo',h.b,asset_type='Clothes',subdiv_levels=1); m,n,l,p=principled(name,Roughness=rough,Sheen_Weight=.15); mm=open(glob.glob(d+'*.mhmat')[0]).read(); ft=lambda key:next((d+x.strip() for x in re.findall(key+r'\s+(\S.*)',mm) if os.path.exists(d+x.strip())),None); t=tex(n,ft('diffuseTexture') or glob.glob(d+'*.png')[0]); hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=val; hs.inputs['Saturation'].default_value=sat; l.new(t.outputs[0],hs.inputs['Color']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*tint,1); l.new(hs.outputs[0],mx.inputs[6]); l.new(mx.outputs[2],p.inputs['Base Color'])
    last=None; g=[x for x in [ft('normalmapTexture')] if x]
    if g: q=tex(n,g[0],'Non-Color'); nm=n.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=nor; l.new(q.outputs[0],nm.inputs[1]); last=nm.outputs[0]
    b0=n.new('ShaderNodeBump'); b0.inputs['Strength'].default_value=.6; b0.inputs['Distance'].default_value=.0012; l.new(t.outputs[0],b0.inputs['Height']); (l.new(last,b0.inputs['Normal']) if last else 0)
    uvn=n.new('ShaderNodeUVMap'); wv=[]
    for ax in 'XY':
        w=n.new('ShaderNodeTexWave'); w.bands_direction=ax; w.inputs['Scale'].default_value=weave/20; w.inputs['Distortion'].default_value=1.2; l.new(uvn.outputs[0],w.inputs['Vector']); wv.append(w)
    a=n.new('ShaderNodeMath'); a.operation='MAXIMUM'; l.new(wv[0].outputs[1],a.inputs[0]); l.new(wv[1].outputs[1],a.inputs[1]); b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.0004; l.new(a.outputs[0],b.inputs['Height']); l.new(b0.outputs[0],b.inputs['Normal']); l.new(b.outputs[0],p.inputs['Normal'])
    o.data.materials.clear(); o.data.materials.append(m); [setattr(f,'material_index',0) for f in o.data.polygons]; h.parts[name]=o
    s_=[x for x in o.modifiers if x.type=='SUBSURF']; [setattr(x,'levels',0) or setattr(x,'render_levels',1) for x in s_]; o['lib']=1; o['over']=over or ''; return o
def garment(h,name,mat,keep,src=('helper-tights',),off=.006,thick=.0025,sub=2,flare=None,wr=.004):
    """clothing cut from the fitted helper shell of the body; keeps the body's skin weights"""
    b=h.b; gi={b.vertex_groups[g].index for g in src}; P=morph(b); ok=np.zeros(len(P),bool); nz=h.nz
    for v in b.data.vertices:
        if any(g.group in gi and g.weight>.5 for g in v.groups): ok[v.index]=True
    fs=[tuple(p.vertices) for p in b.data.polygons if all(ok[i] for i in p.vertices)]; used=sorted({i for f in fs for i in f}); mp={i:j for j,i in enumerate(used)}
    me=bpy.data.meshes.new(name); me.from_pydata([V(P[i]) for i in used],[],[tuple(mp[i] for i in f) for f in fs]); me.update(); o=link(bpy.data.objects.new(name,me))
    for old in used:
        for g in b.data.vertices[old].groups:
            nm=b.vertex_groups[g.group].name
            if nm in h.rig.data.bones: (o.vertex_groups.get(nm) or o.vertex_groups.new(name=nm)).add([mp[old]],g.weight,'REPLACE')
    q=o.modifiers.new('x','SUBSURF'); q.levels=2; dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=me=m2
    nr=[v.normal.copy() for v in me.vertices]; import bmesh
    for v in me.vertices:
        c=v.co.copy(); q=noise.noise(c*13)*.6+noise.noise(c*V((34,34,11)))*.5; v.co=c+nr[v.index]*(off+wr*q)
        if flare: v.co=flare(v.co)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not all(keep(V((v.co.x,v.co.y,v.co.z-nz))) for v in f.verts)],context='FACES')
    for _ in range(14):
        bd=[v for v in bm.verts if v.is_boundary]; new=[]
        for v in bd: nb=[e.other_vert(v).co for e in v.link_edges if e.is_boundary]; new.append(v.co*.4+sum(nb,V((0,0,0)))/max(1,len(nb))*.6)
        for v,c in zip(bd,new): v.co=c
    bm.to_mesh(me); bm.free(); rest_attr(o); hem_attr(o)
    a=o.modifiers.new('arm','ARMATURE'); a.object=h.rig; s=o.modifiers.new('s','SUBSURF'); s.levels=0; s.render_levels=1; t=o.modifiers.new('t','SOLIDIFY'); t.thickness=thick; t.offset=1
    me.materials.append(mat); [setattr(p,'use_smooth',True) for p in me.polygons]; o.parent=h.rig; h.parts[name]=o; return o
def head_info(h):
    M=h.rig.matrix_world@h.rig.pose.bones['head'].matrix; return M,(h.rig.matrix_world@h.rig.pose.bones['head'].tail)
def scalp(h,density_faces=None,extra=None,seed=1):
    b=h.b; gi=b.vertex_groups['scalp'].index; v,f=ev_nomask(b); sv={x.index for x in b.data.vertices if any(g.group==gi and g.weight>.3 for g in x.groups)}
    fs=[p for p in f if all(i in sv for i in p)]; return v,fs
def ev_nomask(b):
    st=[(m,m.show_viewport) for m in b.modifiers if m.type in('MASK','SUBSURF')]
    for m,_ in st: m.show_viewport=False
    bpy.context.view_layer.update(); r=ev(b)
    for m,s in st: m.show_viewport=s
    bpy.context.view_layer.update(); return r
def roots(v,fs,n,rng,acc=None):
    A=[]
    for f in fs: A.append((v[f[1]]-v[f[0]]).cross(v[f[-1]]-v[f[0]]).length)
    A=np.cumsum(A); A/=A[-1]; out=[]
    while len(out)<n:
        f=fs[int(np.searchsorted(A,rng.random()))]; a,b_=rng.random(),rng.random()
        if len(f)==4: p=(v[f[0]]*(1-a)+v[f[1]]*a)*(1-b_)+(v[f[3]]*(1-a)+v[f[2]]*a)*b_
        else:
            if a+b_>1: a,b_=1-a,1-b_
            p=v[f[0]]+(v[f[1]]-v[f[0]])*a+(v[f[2]]-v[f[0]])*b_
        if acc is None or rng.random()<acc(p): out.append(p)
    return out
def curves(name,strands,mat,r0=.00009,r1=.00003,bone=None,h=None):
    c=bpy.data.hair_curves.new(name); c.add_curves([len(s) for s in strands]); P=np.array([q for s in strands for q in s],dtype=np.float32).ravel(); c.points.foreach_set('position',P)
    R=np.concatenate([np.linspace(r0,r1,len(s)) for s in strands]).astype(np.float32); c.points.foreach_set('radius',R) if hasattr(c.points[0],'radius') else None
    c.materials.append(mat); o=link(bpy.data.objects.new(name,c))
    if h:
        bpy.context.view_layer.update(); o.parent=h.rig; o.parent_type='BONE'; o.parent_bone='head'; bpy.context.view_layer.update(); o.matrix_world=Matrix.Identity(4); h.parts[name]=o
    return o
def grow(h,colliders,style,n=14000,L=.5,step=.018,seed=3,mat=None,name='hair',acc=None,off0=.003,layer=.018,jitter=.25,clump=220,cl=.6,r0=.00009,lenvar=.25,fs=None,wet=0,lens=None):
    """style(p,u,s,root)-> wanted direction; strands slide over the colliders"""
    rng=random.Random(seed); v,f0=scalp(h); rt=roots(v,fs or f0,n,rng,acc); bv=bvh(colliders); _,top=head_info(h); C=top+V((0,-.03,-.09)); h.C=C
    G=roots(v,fs or f0,clump,rng,acc); from mathutils.kdtree import KDTree
    kd=KDTree(len(G)); [kd.insert(g,i) for i,g in enumerate(G)]; kd.balance(); out=[]
    def trace(p,lay,ln,sd):
        pts=[p.copy()]; q=p.copy(); d=None; m=max(3,int(ln/step)); 
        for i in range(m):
            w=style(q-C,i*step,p-C,sd); w=w.normalized(); d=w if d is None else (d*.55+w*.45).normalized()
            q=q+d*step; hit=bv.find_nearest(q,.09)
            if hit[0] is not None:
                a,nm,_,dist=hit; o_=off0+lay*min(1,(i+1)/4); side=(q-a).dot(nm)
                if side<o_: q=a+nm*o_
            pts.append(q.copy())
        return pts
    GS=[trace(g,layer*rng.random(),L*(1-lenvar*rng.random())*(lens(g-C) if lens else 1),rng.random()) for g in G]
    for p in rt:
        _,gi,_=kd.find(p); sd=rng.random(); lay=layer*rng.random(); s=trace(p,lay,L*(1-lenvar*rng.random())*(lens(p-C) if lens else 1),(gi*.618)%1); g=GS[gi]; jx=V((rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1)))*jitter*.004
        for i in range(1,len(s)):
            k=min(i,len(g)-1); t=i/len(s); c=cl*t**.7; s[i]=s[i].lerp(g[k]+(jx*(1.4-t*wet)),c)+jx*t*.8+V(noise.noise_vector(s[i]*30+V((gi,0,0))))*.0022*t
        out.append(s)
    return curves(h.name+'_'+name,out,mat,r0=r0,h=h)
def area(l,to,e,s,col,spread=180):
    d=bpy.data.lights.new('L','AREA'); d.energy=e; d.size=s; d.color=col; d.spread=rad(spread); o=link(bpy.data.objects.new('L',d)); o.location=l; o.rotation_euler=(V(to)-V(l)).to_track_quat('-Z','Y').to_euler(); return o
def camera(l,to,lens=85,fs=2.8):
    c=bpy.data.cameras.new('c'); o=link(bpy.data.objects.new('c',c)); SC.camera=o; c.lens=lens; o.location=l; o.rotation_euler=(V(to)-V(l)).to_track_quat('-Z','Y').to_euler(); c.dof.use_dof=True; c.dof.focus_distance=(V(to)-V(l)).length-.07; c.dof.aperture_fstop=fs; return o
def render(path,w,h,spp=48,exp=0):
    r=SC.render; r.engine='CYCLES'; c=SC.cycles; c.samples=spp; c.use_denoising=True; c.max_bounces=6; c.transparent_max_bounces=24; r.resolution_x=w; r.resolution_y=h; r.filepath=path; SC.view_settings.view_transform='AgX'; SC.view_settings.look='AgX - Medium High Contrast'; SC.view_settings.exposure=exp; r.hair_type='STRIP' if hasattr(r,'hair_type') else 0; r.threads_mode='FIXED'; r.threads=os.cpu_count() or 2; bpy.ops.render.render(write_still=True)

def drape(h,name,mat,fn,nu,nv,colliders,follow_arms=False,frames=55,mass=.25,bend=.4,thick=.002,pin=None,off=.016,push=None,clear=.006):
    """real cloth simulation of a sheet laid over the character"""
    v=[V(fn(i/(nu-1),j/(nv-1))) for j in range(nv) for i in range(nu)]; f=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=link(bpy.data.objects.new(name,me)); flat=[(i/(nu-1),0,j/(nv-1)) for j in range(nv) for i in range(nu)]
    cv,cf=[],[]
    for q in colliders:
        a,b=ev_nomask(q) if q is h.b else ev(q); b=[p for p in b if max(p)<13380] if q is h.b else b; k=len(cv); cv+=a; cf+=[tuple(i+k for i in p) for p in b]
    cm=bpy.data.meshes.new('col'); cm.from_pydata(cv,[],cf); co=link(bpy.data.objects.new('col',cm)); c=co.modifiers.new('c','COLLISION'); co.collision.thickness_outer=off; co.collision.cloth_friction=18
    if pin: g=o.vertex_groups.new(name='pin'); g.add([j*nu+i for j in range(nv) for i in range(nu) if pin(i/(nu-1),j/(nv-1))],1,'REPLACE')
    m=o.modifiers.new('cl','CLOTH'); st=m.settings; st.quality=7; st.mass=mass; st.tension_stiffness=st.compression_stiffness=18; st.bending_stiffness=bend; st.air_damping=2; m.collision_settings.distance_min=off; m.collision_settings.collision_quality=3; m.collision_settings.use_self_collision=False
    if pin: st.vertex_group_mass='pin'
    n0=len(v)
    SC.frame_start=1; SC.frame_end=frames+1; m.point_cache.frame_end=frames+1
    for fr in range(1,frames+1): SC.frame_set(fr); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); r=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=r; bpy.data.objects.remove(co); bv=bvh(push or colliders)
    for _ in range(3):
        for q in r.vertices:
            a,nm,_i,dist=bv.find_nearest(q.co)
            if (q.co-a).dot(nm)<clear: q.co=a+nm*clear
        L=[[] for _ in r.vertices]
        for e in r.edges: L[e.vertices[0]].append(e.vertices[1]); L[e.vertices[1]].append(e.vertices[0])
        c=[q.co.copy() for q in r.vertices]
        for i,q in enumerate(r.vertices):
            if L[i]: q.co=c[i]*.6+sum((c[j] for j in L[i]),V((0,0,0)))*(.4/len(L[i]))
    for q in r.vertices:
        a,nm,_i,dist=bv.find_nearest(q.co)
        if (q.co-a).dot(nm)<clear: q.co=a+nm*clear
    rest_attr(o,[(a*1.0,0,c*1.6) for a,b,c in flat]); s=o.modifiers.new('s','SUBSURF'); s.levels=0; s.render_levels=2; t=o.modifiers.new('t','SOLIDIFY'); t.thickness=thick; r.materials.clear(); r.materials.append(mat); [setattr(p,'use_smooth',True) for p in r.polygons]; h.parts[name]=o; o['sim']=2 if follow_arms else 1; return o
def beard(h,mat,n=7000,L=.007,name='beard'):
    b=h.b; v,f=ev_nomask(b); li=b.vertex_groups['lips'].index; hd=b.vertex_groups['head'].index; lv=[v[x.index] for x in b.data.vertices if any(g.group==li and g.weight>.5 for g in x.groups)]; bd={x.index for x in b.data.vertices if x.index<13380}
    c=sum(lv,V((0,0,0)))/len(lv); w=max(p.x for p in lv); kd=__import__('mathutils').kdtree.KDTree(len(lv)); [kd.insert(p,i) for i,p in enumerate(lv)]; kd.balance()
    def acc(p):
        dz=p.z-c.z; ax=abs(p.x)
        if kd.find(p)[2]<.0035: return 0
        a=0
        if dz<.004+max(0,ax-w)*.75 and dz>-.062+ax*.25: a=min(1,(.010+max(0,ax-w)*.75-dz)/.018)*min(1,(dz+.066-ax*.25)/.02)
        if .002<dz<.021-ax*.25 and ax<w*1.15: a=1
        if p.y>c.y+.098: a=0
        return max(0,a*(.75+.5*noise.noise(p*60)))
    fs=[p for p in f if all(i in bd for i in p) and all(v[i].z>c.z-.07 and v[i].z<c.z+.09 for i in p)]; rng=random.Random(5); rt=roots(v,fs,n,rng,acc); bv=BVHTree.FromPolygons(v,fs); out=[]
    for p in rt:
        nm=bv.find_nearest(p)[1]; d=(nm*.6+V((0,-.1,-.8))+V((rng.gauss(0,.25),rng.gauss(0,.25),rng.gauss(0,.2)))).normalized(); l=L*(.5+rng.random()); out.append([p,p+d*l*.5+nm*.0004,p+d*l+V((0,0,-l*.2))])
    return curves(h.name+'_'+name,out,mat,r0=.00011,r1=.00004,h=h)
def bead(h,p,r,col,metal=1,name='bead',rough=.2):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=16,ring_count=8); o=bpy.context.object; m,_,_,q=principled(name,Metallic=metal,Roughness=rough); q.inputs['Base Color'].default_value=(*col,1); o.data.materials.append(m); M=o.matrix_world.copy(); o.parent=h.rig; o.parent_type='BONE'; o.parent_bone='head'; bpy.context.view_layer.update(); o.matrix_world=M; h.parts[name+str(len(h.parts))]=o; return o
def surf(h,x,z,y0=-1): 
    v,f=ev_nomask(h.b); f=[p for p in f if max(p)<13380]; r=BVHTree.FromPolygons(v,f).ray_cast(V((x,y0,z)),V((0,1,0))); return r[0]
def eyes_c(h):
    v,_=ev(h.parts['Eyes']); L=[p for p in v if p.x>0]; return sum(L,V((0,0,0)))/len(L)
def grp(h,g):
    v,_=ev_nomask(h.b); i=h.b.vertex_groups[g].index; q=[v[x.index] for x in h.b.data.vertices if any(a.group==i and a.weight>.5 for a in x.groups)]; return q

def recolor(h,part,col,rough=.6):
    o=h.parts[part]
    for m in o.data.materials:
        for nd in list(m.node_tree.nodes):
            if nd.type=='BSDF_PRINCIPLED':
                for l in list(nd.inputs['Base Color'].links): m.node_tree.links.remove(l)
                nd.inputs['Base Color'].default_value=(*col,1); nd.inputs['Roughness'].default_value=rough

def scalp_tint(h,col,amt=.85):
    b=h.b; i=b.vertex_groups['scalp'].index; a=b.data.attributes.new('scalpm','FLOAT','POINT'); w=np.zeros(len(b.data.vertices),dtype=np.float32)
    for v in b.data.vertices:
        for g in v.groups:
            if g.group==i: w[v.index]=g.weight
    a.data.foreach_set('value',w); m=b.data.materials[0]; n,l=m.node_tree.nodes,m.node_tree.links; p=[x for x in n if x.type=='BSDF_PRINCIPLED'][0]; src=p.inputs['Base Color'].links[0].from_socket
    t=n.new('ShaderNodeAttribute'); t.attribute_name='scalpm'; k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=amt; l.new(t.outputs['Fac'],k.inputs[0]); q=n.new('ShaderNodeMix'); q.data_type='RGBA'; l.new(k.outputs[0],q.inputs[0]); l.new(src,q.inputs[6]); q.inputs[7].default_value=(*col,1); l.new(q.outputs[2],p.inputs['Base Color'])

GOLD=(.80,.50,.14)
def zari(m,axis='X',lo=.07,hi=.93,col=GOLD,scale=60):
    """woven gold border + small motifs, on the fabric's own coordinates"""
    n,l=m.node_tree.nodes,m.node_tree.links; p=[x for x in n if x.type=='BSDF_PRINCIPLED'][0]; src=p.inputs['Base Color'].links[0].from_socket
    a=n.new('ShaderNodeAttribute'); a.attribute_name='rest'; sp=n.new('ShaderNodeSeparateXYZ'); l.new(a.outputs['Vector'],sp.inputs[0]); x=sp.outputs[axis]
    def M(op,q,v=None):
        k=n.new('ShaderNodeMath'); k.operation=op; l.new(q,k.inputs[0]); 
        if v is not None: (l.new(v,k.inputs[1]) if hasattr(v,'links') else setattr(k.inputs[1],'default_value',v))
        return k.outputs[0]
    mask=M('MAXIMUM',M('LESS_THAN',x,lo),M('GREATER_THAN',x,hi))
    vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=scale; l.new(a.outputs['Vector'],vo.inputs['Vector']); mot=M('LESS_THAN',vo.outputs['Distance'],.16); mask=M('MAXIMUM',mask,M('MULTIPLY',mot,.8))
    q=n.new('ShaderNodeMix'); q.data_type='RGBA'; l.new(mask,q.inputs[0]); l.new(src,q.inputs[6]); q.inputs[7].default_value=(*col,1); l.new(q.outputs[2],p.inputs['Base Color']); l.new(M('MULTIPLY',mask,.85),p.inputs['Metallic'])
    return m
def saree(h,col,blouse,skin_waist=(-.36,-.462),gold=GOLD,torn=0,sleeve=.27):
    """blouse, pleated lower drape and a pallu over the left shoulder"""
    nz=h.nz; hi,lo=skin_waist
    def neck(c): return -.125-max(0,.085-abs(c.x))*(.75 if c.y<0 else .9)
    bl=garment(h,'blouse',zari(cloth_mat('bl',blouse,rough=.55,sheen=.2),'Z',-9,99,gold,90),lambda c:hi<c.z<neck(c) and abs(c.x)<sleeve-torn*.05*(1+noise.noise(c*30)),off=.0045,thick=.0018,wr=.002)
    def fl(c):
        f=max(0,1-abs(c.x)/.10)*(c.y<0)*min(1,max(0,(nz+lo-c.z)/.06)); return c+V((0,-1,0))*(.010*f*(1+sin(c.x*260)))+V((c.x,c.y+.03,0))*.05*max(0,(nz+lo-c.z))-V((c.x,c.y+.02,0)).normalized()*.0085*max(0,1-max(0,nz+lo-c.z)/.05)
    sk=garment(h,'lower',zari(cloth_mat('lw',col,rough=.5,sheen=.3),'Z',.13,9,gold,45),lambda c:c.z<lo+.004*sin(c.x*30) and (not torn or c.z>-1.25+.12*noise.noise(c*9)),src=('helper-skirt',),off=.012,flare=fl,wr=.005)
    bv=bvh([h.b,bl,sk]); ax=V((0,-.02,0))
    bv2=bvh([h.b,bl])
    def on(th,z,off,bv=bv):  # outer surface point at an angle round the torso
        d=V((sin(th),-cos(th),0)); o_=V((0,-.03,z)); r=bv2.ray_cast(o_,d); q=r[0] if r[0] else o_+d*.12; return q+d*(off+(.006 if z>nz+hi else 0)+(.018*min(1,max(0,(nz+lo+.01-z)/.02)) if off>.01 else 0))
    sh=bv.ray_cast(V((.105,-.02,nz-.012)),V((0,0,-1)))[0]
    def path(u,v):
        w=(u-.5); pl=.006*sin(u*2*pi*6)
        A=on(rad(-55)+w*.6,nz+lo-.05,.002+pl*.2,bv2)     # tucked at the right hip
        if v<.5:
            t=v/.5; e=t*t*(3-2*t); th=rad(-50+80*t)+w*.10; z=nz+lo+.03+t*(sh.z-nz-lo-.10)+w*(.29-.16*t)*min(1,.35+t*1.6); q=on(max(-1.4,min(.95,th)),min(z,sh.z-.045),.014+pl)
            return A.lerp(q,min(1,t*4))
        if v<.6:
            t=(v-.5)/.1; a=pi*t; x=.128+w*.10; g=bv.ray_cast(V((x,-.02,nz-.012)),V((0,0,-1)))[0] or sh; return V((x,-.02-.085*cos(a),min(g.z,nz-.052)+.014+pl-.055*abs(cos(a))**2))
        t=(v-.6)/.4; q=on(rad(180-38)-w*.75,sh.z-.05-t*.62,.016+pl); return q
    m=cloth_mat('pal_'+h.name,col,rough=.5,sheen=.3); zari(m,'X',.075,.925,gold,45)
    pl=drape(h,'pallu',m,path,34,110,[h.b],frames=14,mass=.15,bend=.25,thick=.0012,push=[h.b,bl],clear=.004,pin=lambda u,v:v<.63)
    if torn:
        import bmesh
        bm=bmesh.new(); bm.from_mesh(pl.data); k=[f for f in bm.faces if noise.noise(f.calc_center_median()*22)>.42 and f.calc_center_median().z<nz-.2]; bmesh.ops.delete(bm,geom=k,context='FACES'); bm.to_mesh(pl.data); bm.free()
    return bl,sk,pl
def jewel_mat(name,col=GOLD,metal=1,rough=.22):
    m,_,_,q=principled(name,Metallic=metal,Roughness=rough); q.inputs['Base Color'].default_value=(*col,1); return m
def attach(h,o,bone='head'):
    M=o.matrix_world.copy(); o.parent=h.rig; o.parent_type='BONE'; o.parent_bone=bone; bpy.context.view_layer.update(); o.matrix_world=M; h.parts[o.name+str(len(h.parts))]=o; return o
def ball(p,r,m,sz=1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=12,ring_count=8); o=bpy.context.object; o.scale.z=sz; o.data.materials.append(m); bpy.ops.object.shade_smooth(); bpy.context.view_layer.update(); return o
def jhumka(h,m):
    for sx in(1,-1):
        q=[a for a in grp(h,'ears') if a.x*sx>0]; lo=min(q,key=lambda a:a.z)+V((sx*.003,-.002,-.002)); attach(h,ball(lo,.0055,m))
        bpy.ops.mesh.primitive_cone_add(radius1=.010,radius2=.003,depth=.013,location=lo+V((0,0,-.014)),vertices=24); o=bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); bpy.context.view_layer.update(); attach(h,o)
        for i in range(9): a=i/9*2*pi; attach(h,ball(lo+V((.0088*cos(a),.0088*sin(a),-.0225)),.0018,m))
def necklace(h,m,drop=.14,r=.0022,colliders=None,pend=None,back=-.03):
    """a bead string pulled tight over neck and chest, evenly spaced. m: one material or a list to alternate"""
    m=m if isinstance(m,(list,tuple)) else [m]
    bv=bvh(colliders or [h.b]); nz=h.nz; K=160; P=[]
    for i in range(K):
        a=i/K*2*pi; f=(1+cos(a))/2; P.append(V((sin(a)*(.075+.012*sin(a)**2),-.02-.115*(2*f-1),nz+back-(drop+back)*f**1.25)))
    for _ in range(40):
        for i in range(K):
            q=P[i]*.4+(P[i-1]+P[(i+1)%K])*.3 if _ and 6<i<K-6 else P[i]; a_,nm,_i,_d=bv.find_nearest(q); P[i]=a_+nm*(r+.001) if a_ else q
    L=[0]
    for i in range(K): L.append(L[-1]+(P[(i+1)%K]-P[i]).length)
    c=int(L[-1]/(r*2.25))
    for k in range(c):
        d=L[-1]*k/c; i=int(np.searchsorted(L,d,side='right'))-1; t=(d-L[i])/max(1e-9,L[i+1]-L[i]); q=P[i%K].lerp(P[(i+1)%K],t)
        if q.y<.03: attach(h,ball(q,r,m[k%len(m)]),'spine01')
    if pend: a_,nm,_i,_d=bv.find_nearest(P[0]+V((0,0,-.008))); attach(h,ball(a_+nm*.004,.0085,pend),'spine01')
def bangles(h,m):
    for s in 'LR':
        pb=h.rig.pose.bones['lowerarm02.'+s]; T_=h.rig.matrix_world@pb.tail; A=h.rig.matrix_world@pb.head; ax=(T_-A).normalized()
        for i in range(7):
            bpy.ops.mesh.primitive_torus_add(major_radius=.0315,minor_radius=.0017,location=T_-ax*(.012+.0055*i),major_segments=36,minor_segments=6); o=bpy.context.object; o.rotation_euler=ax.to_track_quat('Z','Y').to_euler(); o.data.materials.append(m[i%len(m)]); bpy.context.view_layer.update(); attach(h,o,'lowerarm02.'+s)
def kajal(h,skin,kw,extra=()):
    e=eyes_c(h); b=h.b; b.data.materials[0]=skin_mat(h.name+'_skinK',skin,**kw,spots=[((sx*(e.x+dx),e.y-.008,e.z+dz),.0125,(.22,.17,.16)) for sx in(1,-1) for dx,dz in((-.009,0),(0,.001),(.009,.001))]+list(extra))

def skirt(h,mat,lo=-.40,name='lower',zhem=None):
    nz=h.nz
    def fl(c): return c+V((c.x,c.y+.03,0))*.07*max(0,nz+lo-c.z)+V((0,-.006*sin(c.x*170)*(c.y<0),0))
    return garment(h,name,mat,lambda c:c.z<lo,src=('helper-skirt',),off=.012,flare=fl,wr=.006)
def bindi(h,mat,r=.004,up=.024):
    e=eyes_c(h); q=ball(surf(h,0,e.z+up),r,mat); q.scale.y=.22; bpy.context.view_layer.update(); return attach(h,q)
from mathutils.kdtree import KDTree
def bind(h,o,drop,smooth=14):
    """give a simulated cloth sheet skin weights copied from the nearest body skin, and un-pose it"""
    b=h.b; v,_=ev_nomask(b); N=13380; kd=KDTree(N); [kd.insert(v[i],i) for i in range(N)]; kd.balance(); bones=[x.name for x in h.rig.data.bones]; ix={n:i for i,n in enumerate(bones)}; me=o.data; n=len(me.vertices); W=np.zeros((n,len(bones)))
    for q in me.vertices:
        for g in b.data.vertices[kd.find(q.co)[1]].groups:
            nm=b.vertex_groups[g.group].name
            if nm in ix:
                while any(d in nm for d in drop) and h.rig.data.bones[nm].parent: nm=h.rig.data.bones[nm].parent.name
                W[q.index,ix[nm]]+=g.weight
    W/=W.sum(1,keepdims=True)+1e-9; E=np.array([e.vertices[:] for e in me.edges])
    for _ in range(smooth):
        A=W.copy(); c=np.ones(n); np.add.at(A,E[:,0],W[E[:,1]]); np.add.at(A,E[:,1],W[E[:,0]]); np.add.at(c,E.ravel(),1); W=A/c[:,None]
    keep=np.argsort(-W,1)[:,:6]; Z=np.zeros_like(W); np.put_along_axis(Z,keep,np.take_along_axis(W,keep,1),1); W=Z/Z.sum(1,keepdims=True)
    B=np.array([np.array(h.rig.pose.bones[x].matrix@h.rig.data.bones[x].matrix_local.inverted()) for x in bones]); M=np.einsum('vb,bij->vij',W,B); co=np.array([[*q.co,1] for q in me.vertices]); r=np.einsum('vij,vj->vi',np.linalg.inv(M),co)[:,:3]
    for j,x in enumerate(bones):
        q=[i for i in range(n) if W[i,j]>1e-4]
        if q:
            g=o.vertex_groups.new(name=x); [g.add([i],float(W[i,j]),'REPLACE') for i in q]
    me.vertices.foreach_set('co',r.ravel().astype(np.float32)); me.update(); a=o.modifiers.new('arm','ARMATURE'); a.object=h.rig; o.modifiers.move(len(o.modifiers)-1,0); o.parent=h.rig

def shawl(h,mat,under=()):
    """cloth over the head, falling down both sides (cloth simulation). Call after hair. under: garments it lies on"""
    top=head_info(h)[1]
    def sh(u,v):
        x=(u-.5)*1.3; sx=1 if x>0 else -1; ax=abs(x); R=.108; arc=R*pi/2; y=-.075+v*.62
        if ax<arc: px=sx*R*sin(ax/R); pz=R*cos(ax/R)-R
        else: q=ax-arc; px=sx*(R+min(.14,max(0,q-.10)*.9)+.006*sin(v*40)); pz=-R-q*.85
        bk=max(0,y-.10); return (px,top.y+.02+min(y,.10)+bk*.25,top.z+.022+pz-bk*.9-.10*max(0,-y-.02))
    return drape(h,'shawl',mat,sh,60,40,[h.b],frames=34,mass=.25,bend=.12,push=[h.b,h.parts['Eyes'],*under],pin=lambda u,v:v<.3 and abs(u-.5)<.05)
def tidy_clothes(h,gap=.003):
    """build.py runs this: pushes library garments clear of what is under them and hides the skin they cover, so nothing pokes through"""
    lib=[o for o in h.parts.values() if o and o.get('lib')]
    if not lib: return
    b=h.b; v,f=ev_nomask(b); N=13380; f=[p for p in f if max(p)<N]; skin=BVHTree.FromPolygons(v[:N],f)
    def base(o):
        st=[(m,m.show_viewport) for m in o.modifiers if m.type in('SUBSURF','SOLIDIFY','MASK')]
        for m,_ in st: m.show_viewport=False
        bpy.context.view_layer.update(); r=ev(o)
        for m,q in st: m.show_viewport=q
        return r
    def push(o,bv,d,reach):
        for _ in range(4):
            q,_f=base(o); R3=o.matrix_world.to_3x3().inverted(); D=[None]*len(q)
            for i,p in enumerate(q):
                a,nm,_i,dist=bv.find_nearest(p,reach)
                if a is not None and (p-a).dot(nm)<d: D[i]=nm*(d-(p-a).dot(nm))
            if not any(D): break
            nb=[[] for _ in q]
            for e in o.data.edges: x,y=e.vertices; nb[x].append(y); nb[y].append(x)
            for i,vv in enumerate(o.data.vertices): # neighbours follow a little, so no dents
                k=D[i] or (sum((D[j] for j in nb[i] if D[j]),V((0,0,0)))/max(1,len(nb[i])))
                vv.co+=R3@k
            o.data.update()
    for o in lib: push(o,skin,gap,.03)
    for o in lib:
        u=h.parts.get(o['over'])
        if u: push(o,BVHTree.FromPolygons(*base(u)),gap+.002,.03)
    bpy.context.view_layer.update(); G=bvh(lib)
    M=[False]*N; nr=[V((0,0,0)) for _ in range(N)]
    for p in f:
        k=(v[p[1]]-v[p[0]]).cross(v[p[2]]-v[p[0]])
        for i in p: nr[i]+=k
    for i in range(N):
        d=nr[i].normalized() if nr[i].length>0 else None
        if d: M[i]=G.ray_cast(v[i]-d*.004,d,.09)[0] is not None
    for _ in range(3): # stay clear of necklines, cuffs and hems
        E=M[:]
        for p in f:
            if not all(M[i] for i in p):
                for i in p: E[i]=False
        M=E
    c=[i for i in range(N) if M[i]]; g=b.vertex_groups.new(name='covered'); g.add(c,1,'REPLACE'); m=b.modifiers.new('covered','MASK'); m.vertex_group='covered'; m.invert_vertex_group=True; b.modifiers.move(len(b.modifiers)-1,next((i for i,x in enumerate(b.modifiers) if x.type=='SUBSURF'),len(b.modifiers)-1)); print('skin hidden under clothes:',len(c),'points',flush=True)
