from eng import *
import bmesh
FIRE=(1,.70,.43); MOON=(.42,.60,1); FOG.update(D=60,col=(.030,.049,.070))
def box(name,c,s,m,bev=.006):
    x,y,z=[q/2 for q in s]; o=mesh(name,[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m); o.location=c
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
def put(k,p,s=1,rz=0): return [inst(o,p,s,rad(rz)) for o in gltf(k)]
class House: pass
def house(open_=0,lantern=(-1.15,1.35,.55),props=True):
    """one old room. Back wall y=2.2 with a plank door (hinge on its right side) and a barred window; the camera side is open"""
    h=House(); W=texmat('wall','worn_plaster_wall',.55,.50,.1,1.4,(1,.90,.76)); W2=texmat('wall2','damaged_plaster',.5,.45,.1,1.4,(1,.88,.74)); wood=texmat('wood','old_planks_02',1.0,.38,.05,1.5,(1,.86,.72)); dark=texmat('dark','worn_planks',.8,.30,.05,1.2,(1,.85,.7)); iron=mat('iron',(.05,.045,.04),.5,.9)
    mesh('floor',[(-2.4,-3.4,0),(2.4,-3.4,0),(2.4,2.2,0),(-2.4,2.2,0)],[(0,1,2,3)],texmat('floor','clay_floor_001',.45,.55,-.05,1.5))
    Y=2.28; T=.16  # back wall built round the openings: door x .10..1.10, window x -1.45..-.65 z 1.0..1.85
    for a,b,c,d in((-2.4,-1.45,0,2.7),(-.65,.10,0,2.7),(1.10,2.4,0,2.7),(-1.45,-.65,0,1.0),(-1.45,-.65,1.85,2.7),(.10,1.10,2.05,2.7)): box('bw',((a+b)/2,Y,(c+d)/2),(b-a,T,d-c),W,0)
    box('lw',(-2.45,-.6,1.35),(.12,5.8,2.7),W2,0); box('rw',(2.45,-.6,1.35),(.12,5.8,2.7),W2,0); box('ceil',(0,-.6,2.75),(4.9,5.8,.08),dark,0)
    for x in(-1.6,-.5,.6,1.7): box('beam',(x,-.6,2.64),(.12,5.8,.15),wood,.012)
    for a in((.06,2.18,1.04),(1.14,2.18,1.04)): box('jamb',a,(.09,.10,2.08),wood)
    box('lintel',(.6,2.18,2.09),(1.20,.10,.11),wood); box('wf1',(-1.05,2.18,.97),(.96,.12,.07),wood); box('wf2',(-1.05,2.18,1.88),(.96,.12,.07),wood); box('wf3',(-1.48,2.18,1.42),(.07,.10,.9),wood); box('wf4',(-.62,2.18,1.42),(.07,.10,.9),wood)
    for i in range(6): bpy.ops.mesh.primitive_cylinder_add(radius=.009,depth=.9,location=(-1.45+.8*(i+.5)/6,2.24,1.42),vertices=12); bpy.context.object.data.materials.append(iron)
    E=bpy.data.objects.new('door',None); link(E); E.location=(1.095,2.20,0); h.door=E; r=random.Random(3)
    for i in range(6): o=box('plank',(-.082-i*.164,0,1.02),(.160,.045+r.uniform(-.006,.006),2.02),wood); o.parent=E
    for z in(.35,1.05,1.72): o=box('bar',(-.49,-.040,z),(.94,.035,.12),wood); o.parent=E
    h.bolt=box('bolt',(-.80,-.075,1.18),(.34,.022,.022),iron,.004); h.bolt.parent=E
    for x in(-.68,-.92): o=box('stap',(x,-.066,1.18),(.03,.05,.055),iron,.004); o.parent=E
    for z in(.35,1.72): o=box('hinge',(-.16,-.064,z),(.30,.010,.045),iron,.003); o.parent=E
    h.set=lambda a:setattr(E,'rotation_euler',(0,0,rad(-a))); h.set(open_)
    # outside: moonlit fog
    if os.path.exists(F+"pl/a.exr"):
        im=bpy.data.images.load(F+"pl/a.exr"); m=bpy.data.materials.new('woods'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); x=n.new('ShaderNodeTexImage'); x.image=im; x.extension='MIRROR'; e=n.new('ShaderNodeEmission'); e.inputs[1].default_value=1.1; oo=n.new('ShaderNodeOutputMaterial'); l.new(x.outputs[0],e.inputs[0]); l.new(e.outputs[0],oo.inputs[0]); m['nofog']=1; w=mesh('woods',[(-13.8,11,-5.6),(13.8,11,-5.6),(13.8,11,10.8),(-13.8,11,10.8)],[(0,1,2,3)],m); u=w.data.uv_layers.new(); [setattr(u.data[i],'uv',p) for i,p in enumerate(((-1,0),(2,0),(2,1),(-1,1)))]; w.visible_diffuse=w.visible_glossy=w.visible_shadow=False
    mesh('ground',[(-14,2.36,-.06),(14,2.36,-.06),(14,26,-.06),(-14,26,-.06)],[(0,1,2,3)],texmat('gr','forest_leaves_02',.45,.5)); h.moon=area((.9,6.5,3.6),(.4,1.2,.4),260,1.2,MOON,'moonin')
    if props:
        put('small_wooden_table_01',(-1.25,1.55,0),1.0,4); put('wooden_stool_01',(-.35,1.75,0),1,20); put('planter_pot_clay',(-1.95,1.8,0),1.5); put('brass_pot_01',(1.55,1.85,0),1.1,30); put('brass_vase_02',(1.95,1.65,0),1.1); put('wicker_basket_01',(1.9,1.0,0),1.3,70); put('old_bed_frame',(-1.85,-.3,0),1,0)
    h.lan=[inst(o,lantern,1.15) for o in gltf('Lantern_01')]; f=bpy.data.lights.new('fire','POINT'); f.color=(1,.60,.30); f.shadow_soft_size=.05; h.fire=link(bpy.data.objects.new('fire',f)); h.fire.location=V(lantern)+V((0,0,.14)); h.halo=halo(V(lantern)+V((0,-.03,.12)),.40,(1,.48,.14),1.6); h.E=30
    def flick(t,k=1): f.energy=h.E*k*(1+.12*nz(t,3,7)+.07*nz(t,4,15)); 
    def move(p):
        for o in h.lan: o.location=p
        h.fire.location=V(p)+V((0,0,.14)); h.halo.location=V(p)+V((0,-.03,.12))
    h.flick=flick; h.move=move; 
    for o in h.lan:
        o.visible_shadow=False
    tame(.55,.8,('small_wooden','stool','bed_frame','wicker')); return h
def phone(on=True):
    m=mat('ph',(.012,.012,.014),.15,coat=1); b=box('phone',(0,0,0),(.076,.158,.0085),m,.004); s=mesh('scr',[(-.0355,-.075,.0046),(.0355,-.075,.0046),(.0355,.075,.0046),(-.0355,.075,.0046)],[(0,1,2,3)]); u=s.data.uv_layers.new()
    for i,p in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=p
    q=mat('scrm',(0,0,0),.1,emit=(1,1,1),es=2.2); n,l=q.node_tree.nodes,q.node_tree.links; t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(F+'phone.png'); l.new(t.outputs[0],n['Principled BSDF'].inputs['Emission Color']); s.data.materials.append(q); s.parent=b; return b
def key(hd,side=-1,warm=8,rim=12,fill=1.2,col=FIRE,top=.4):
    hd=V(hd); return [area(hd+V((side*.8,-1.1,top)),hd,warm,.35,col),area(hd+V((-side*.9,.75,.45)),hd,rim,.35,MOON),area(hd+V((-side*.9,-1.0,-.1)),hd,fill,.8,(.75,.85,1))]
def wet(c,k=.5):
    for o in c.obs:
        for s in o.material_slots:
            m=s.material
            if not m or not m.node_tree: continue
            for q in m.node_tree.nodes:
                if q.type=='BSDF_PRINCIPLED' and 'eye' not in m.name.lower() and not q.inputs['Roughness'].links: q.inputs['Roughness'].default_value*=k; q.inputs['Coat Weight'].default_value=.35 if 'skin' in m.name else .1; q.inputs['Coat Roughness'].default_value=.18
                if q.type=='BSDF_HAIR_PRINCIPLED': q.inputs['Roughness'].default_value=.16
def white_eyes(c):
    """returns f(k): 0 normal eyes, 1 dead white"""
    L=[]
    for m in bpy.data.materials:
        if m.name.startswith(c.who+'.') and m.name.split('.')[1]==c.who+'_eye':
            n,l=m.node_tree.nodes,m.node_tree.links; p=next(q for q in n if q.type=='BSDF_PRINCIPLED'); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(p.inputs['Base Color'].links[0].from_socket,x.inputs[6]); x.inputs[7].default_value=(.60,.66,.70,1); l.new(x.outputs[2],p.inputs['Base Color']); x2=n.new('ShaderNodeMix'); x2.data_type='RGBA'; x2.inputs[6].default_value=(0,0,0,1); x2.inputs[7].default_value=(.75,.85,1,1); l.new(x2.outputs[2],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.05; L.append((x,x2))
    assert L,'eyes'
    return lambda k:[(setattr(a.inputs[0],'default_value',k*.93),setattr(b.inputs[0],'default_value',k)) for a,b in L]
def knock(t,at): return sum(exp(-(t-a)*22)*sin((t-a)*70) for a in at if t>a)
def plateq(k,p,to,lens,dist,gain=1,blur=0,s=1):
    """forest background plate fixed in front of the given camera"""
    p=V(p); to=V(to); M=Matrix.Translation(p)@(to-p).to_track_quat('-Z','Y').to_matrix().to_4x4(); json.dump(dict(m=[list(r) for r in M],lens=lens/1.35/s),open(F+f'pl/_{os.getpid()}.json','w'))
    im=F+f'pl/{k}.exr'; tmp=F+f'pl/_{os.getpid()}'; 
    if not os.path.exists(tmp): os.symlink(im,tmp)
    o=backdrop(tmp,dist,860,1530,gain,blur); os.remove(tmp); os.remove(tmp+'.json'); return o
def torch(dark=False):
    def cyl(r1,r2,L,z,m): bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r1,radius2=r2,depth=L,location=(0,0,z)); o=bpy.context.object; bpy.ops.object.shade_auto_smooth(); o.data.materials.append(m); return o
    al=mat('alu',(.05,.05,.055),.3,1); lm=mat('lens',(1,1,1),.1,emit=(1,.93,.8),es=30); fl=[cyl(.016,.016,.15,0,al),cyl(.016,.027,.035,.092,al),cyl(.027,.027,.022,.120,al),cyl(.024,.024,.002,.1315,lm)]; bpy.context.view_layer.update(); fm=[o.matrix_world.copy() for o in fl]; tl=spot((0,0,0),(0,-1,0),500,50,(1,.95,.82),.5,.02); tb=halo((0,0,0),.30,(1,.90,.70),2.0)
    def at(p,d,on=1,hr=.30):
        p=V(p); d=V(d).normalized(); r=Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4()
        for o,m in zip(fl,fm): o.matrix_world=r@m
        q=p+d*.14; tl.location=q+d*.01; tl.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); tb.location=q; tl.data.energy=500*on; lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=30*on; tb.scale=(hr*max(on,.001),)*3
    return at
def photo():
    """garlanded wedding picture"""
    for o in gltf('fancy_picture_frame_01'):
        q=link(bpy.data.objects.new('frame',o.data)); q.matrix_world=Matrix.Translation((-.28,2.185,1.62))@Euler((0,rad(90),0)).to_matrix().to_4x4()@o.matrix_world.to_3x3().to_4x4()
    m=mat('pic',(0,0,0),.25); n,l=m.node_tree.nodes,m.node_tree.links; t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(F+'bride.png'); l.new(t.outputs[0],n['Principled BSDF'].inputs['Base Color'])
    s=mesh('pic',[(-.28-.20,2.172,1.62-.27),(-.28+.20,2.172,1.62-.27),(-.28+.20,2.172,1.62+.27),(-.28-.20,2.172,1.62+.27)],[(0,1,2,3)],m); u=s.data.uv_layers.new(); [setattr(u.data[i],'uv',p) for i,p in enumerate(((0,0),(1,0),(1,1),(0,1)))]
    r=random.Random(5); ms=[mat('mg%d'%i,c,.8) for i,c in enumerate(((.55,.17,.01),(.62,.30,.02),(.42,.09,.01)))]
    N=74
    for i in range(N):
        u_=i/(N-1); x=-.28+.27*(2*u_-1)/(1+.0); k=abs(2*u_-1); z=1.93-(.70*(1-k**2.6)); x=-.28+.265*np.sign(2*u_-1)*(1-(1-k)**2.2)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r.uniform(.017,.023),location=(x+r.uniform(-.004,.004),2.150-r.uniform(0,.008),z)); o=bpy.context.object
        for v in o.data.vertices: v.co*=1+.22*noise.noise(v.co*190+V((i,0,0)))
        bpy.ops.object.shade_smooth(); o.data.materials.append(ms[r.randrange(3)])
