# Part 1: python p1.py <shot> <w> <h> <spp> <out> [t0,t1,...| all] [threads] [fps]
import sys,time; T0=time.time(); from eng import *
shot,W,H,SPP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; ts=sys.argv[6]; TH=int(sys.argv[7]) if len(sys.argv)>7 else 2; FPS=int(sys.argv[8]) if len(sys.argv)>8 else 12; PART=sys.argv[9] if len(sys.argv)>9 else '0/1'
SH=dict(a=(0,4.2),b=(4.2,7.9),c=(7.9,11.5),d=(11.5,15.0),e=(15.0,17.6),f=(17.6,21.6),g=(21.6,24.1),h=(24.1,28.7),i=(28.7,30))
PL=ts=='plate'; FOG.update(D=26,col=(.030,.049,.070)); forest(trees=PL or 'full' in sys.argv)
CY=2.0; hz=dict(a=.05)
carobj=car(CY,on=shot not in 'hi') if PL and shot!='a' and shot!='b' or shot in 'ab' and not PL else []
WARM=(1,.80,.55); MOON=(.42,.60,1)
sun=bpy.data.lights.new('moon','SUN'); sun.energy=1.1 if PL else .25; sun.color=MOON; sun.angle=.05; so=link(bpy.data.objects.new('moon',sun)); so.rotation_euler=(rad(48),rad(-28),0)
class Dummy:
    def __getattr__(s,n):
        if n in('bone',): return lambda *a:V((50,50,0))
        return lambda *a,**k:s
def chars(*w): return [Dummy() if PL else Char(x) for x in w]
def ambers(t):
    for m in bpy.data.materials:
        if m.name.startswith('amber'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=18 if (t%1.0)<.5 else 0
if shot in 'ab':
    n,k=chars('naina','kabir'); n.place(-.40,.35,18) if shot=='a' else n.place(-.27,.30,24); k.place(.44,.55,-14) if shot=='a' else k.place(.33,.52,-20)
    if shot=='b': area((-1.0,-2.6,2.0),(.1,.4,1.45),36,.8,WARM); area((1.8,2.0,2.4),(0,.4,1.4),40,.5,MOON)
    else: area((-2.2,-4,3.2),(0,.4,1.2),45,1.2,MOON)
    def anim(t):
        hug(n,1,t); n.head(4,0,-20+34*ss(1.2,2.6,t)-30*ss(5.0,6.0,t)); n.gaze=(8*sin(t*.9),0); n.x(browInnerUp=.35,eyeWide=.12)
        k.p('upperarm01.R',-14,0,0).p('lowerarm01.R',-52-5*sin(t*1.8),0,30); fist(k,'R',22); fist(k,'L',25); k.head(17-16*ss(5.4,6.2,t),0,8-26*ss(5.4,6.2,t)); k.gaze=(0,-6*(1-ss(5.4,6.2,t))); k.x(browDown=.35)
        if shot=='a': u=t/4.2; cam((-.9+.35*u,-7.6+1.5*u,1.05+.1*u),(0,.6,1.45),40,5.6,shake=.015,t=t)
        else: u=(t-4.2)/3.7; cam((.30-.25*u,-2.75+.25*u,1.46),(.04,.4,1.36),50,1.7,shake=.012,t=t)
elif shot in 'cfg':
    n,=chars('naina'); n.place(-.3,.2,14); hd=V((-.3,.17,1.52))
    area(hd+V((-.8,-1.1,.55)),hd,9 if shot=='c' else 7,.35,WARM); area(hd+V((.9,.75,.45)),hd,12,.35,MOON); area(hd+V((.9,-1.0,-.1)),hd,1.3,.8,(1,.82,.66))
    if shot=='c': n.say('1A1',8.0)
    if shot=='g': n.say('1A2',21.7)
    def anim(t):
        hug(n,.8,t)
        if shot=='c':
            u=(t-7.9)/3.6; n.x(browInnerUp=.55,eyeWide=.15,mouthFrown=.12); n.head(0,-3,14-22*ss(8.9,9.6,t)+30*ss(10.0,10.9,t)); n.gaze=(10-18*ss(8.8,9.3,t)+20*ss(9.9,10.5,t),0); cam(hd+V((.28-.1*u,-1.35+.12*u,.02)),hd+V((0,0,-.06)),74,2.8,shake=.008,t=t)
        elif shot=='f':
            u=(t-17.6)/4; w=ss(18.0,18.35,t); v=ss(20.0,20.4,t); n.x(browInnerUp=.25+.55*w,eyeWide=.1+.45*w+.35*v,jawOpen=.05+.12*w,mouthStretch=.15*w,browOuterUp=.3*w); n.head(4-6*w,-4*w,-22+20*w+30*v); n.gaze=(-10+22*w+4*v,2*w); cam(hd+V((-.30+.12*u,-1.10+.32*u,.01)),hd+V((0,0,-.035-.0*u)),66,2.4,shake=.007,t=t)
        else:
            u=(t-21.6)/2.5; n.x(browInnerUp=.75,eyeWide=.3,mouthSmile=.18*ss(21.7,22.4,t)*(1-ss(23.2,23.8,t)),jawOpen=.03); n.head(-2,5,16+4*u); n.gaze=(8,0); n.p('spine01',3*u); cam(hd+V((.20,-.82+.06*u,.0)),hd+V((0,0,-.035)),66,2.2,shake=.008,t=t)
elif shot=='d':
    k,=chars('kabir'); k.place(.44,.4,-12); hd=V((.44,.37,1.62)); k.say('1K1',11.7)
    area(hd+V((.8,-1.1,.5)),hd,11,.35,WARM); area(hd+V((-.9,.75,.5)),hd,24,.35,MOON); area(hd+V((-.9,-1.0,.1)),hd,2.2,.8,(.8,.88,1))
    def anim(t):
        u=(t-11.5)/3.5; k.head(-1+5*ss(12.3,12.6,t)*(1-ss(12.6,13.0,t)),3,-12+18*ss(12.9,13.6,t)-6*ss(14.2,14.8,t)); k.x(browInnerUp=.25,browDown=-.15); k.gaze=(-8+10*ss(12.8,13.2,t),0); w=ss(11.9,12.4,t)*(1-ss(13.0,13.5,t)); k.p('upperarm01.R',-30*w).p('lowerarm01.R',-70*w,0,10*w).p('wrist.R',25*w); cam(hd+V((-.26+.08*u,-1.42+.10*u,.0)),hd+V((0,0,-.05)),74,4.5,shake=.008,t=t)
elif shot=='e':
    TW=80
    n,k=chars('naina','kabir'); n.place(-.50,.15,-4); FOG['D']=20
    def cyl(r1,r2,L,z,m): bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r1,radius2=r2,depth=L,location=(0,0,z)); o=bpy.context.object; bpy.ops.object.shade_auto_smooth(); o.data.materials.append(m); return o
    al=mat('alu',(.05,.05,.055),.3,1); fl=[cyl(.016,.016,.15,0,al),cyl(.016,.027,.035,.092,al),cyl(.027,.027,.022,.120,al),cyl(.024,.024,.002,.1315,mat('lens',(1,1,1),.1,emit=(1,.93,.8),es=30))]; bpy.context.view_layer.update(); flm=[o.matrix_world.copy() for o in fl]; tl=spot((0,0,0),(0,-1,0),7000,50,(1,.95,.82),.5,.02); tb=halo((0,0,0),.42,(1,.90,.70),2.0); area((1.6,2.2,2.6),(-.3,.1,1.5),30,.6,WARM)
    def anim(t):
        u=(t-15)/2.6; y=-1.0-u*3.6; w=2*pi*t*.92; k.place(.62+.12*u,y,2*sin(w),.018*abs(sin(w)))
        for s,x in(('L',1),('R',-1)):
            q=x*sin(w); k.p('upperleg01.'+s,-20*q); k.p('lowerleg01.'+s,24*max(0,cos(w)*x)+4); k.p('foot.'+s,-6*q); k.p('upperarm01.'+s,(16*q if s=='L' else -18+3*q)); k.p('lowerarm01.'+s,-12 if s=='L' else -30)
        fist(k,'R',62); k.p('lowerarm02.R',0,TW*.5,0).p('wrist.R',0,TW*.5,0); fist(k,'L',25); k.p('spine03',4,0,5*sin(w)); k.head(0,0,16*sin(t*1.7)); hug(n,.8,t); n.head(2,0,6); cam((-.55,2.15-.25*u,1.72),(.16,-2.2,1.30),38,3.5,focus=3.2,shake=.014,t=t)
        n.wind=.006
    def post(t):
        p=(k.bone('finger3-1.R',False)+k.bone('finger3-2.R'))/2+V((0,.005,0)); d=V((.12*sin(t*1.9),-1,-.30)); r_=Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4()
        for o,m_ in zip(fl,flm): o.matrix_world=r_@m_
        p=p+d.normalized()*.14; tl.location=p+d.normalized()*.01; tl.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); tb.location=p
elif shot=='h':
    a,=chars('amma'); a.place(.10,-.35,-8); hd=V((.10,-.40,1.42)); a.say('1B1',24.2); lt=[inst(o,(0,0,0),1.15) for o in gltf('Lantern_01')]; fire=bpy.data.lights.new('fire','POINT'); fire.color=(1,.52,.18); fire.shadow_soft_size=.03; fo=link(bpy.data.objects.new('fire',fire)); fh=halo((0,0,0),.34,(1,.48,.14),2.2); area(hd+V((-.9,.8,.6)),hd,12,.35,MOON); [setattr(m_,'diffuse_color',(1,1,1,1)) for m_ in ()]; area(hd+V((-.45,-1.0,.15)),hd,3.2,.5,(1,.62,.34)); area(hd+V((.55,-.5,.0)),hd,2.6,.25,(1,.52,.20)); FOG['D']=20
    for m_ in bpy.data.materials:
        if m_.name.startswith(('amma.blouse','amma.pal')):
            for q_ in m_.node_tree.nodes:
                if q_.type=='VALTORGB': [setattr(e_,'color',[v_*.42 for v_ in e_.color[:3]]+[1]) for e_ in q_.color_ramp.elements]
    def anim(t):
        e=ss(24.0,24.5,t); a.place(.10,-.10-.25*e,-8); a.x(browDown=.45,eyeWide=.45*ss(25.9,26.4,t)+.15,browInnerUp=-.1,noseSneer=.15); a.head(3-3*e,0,-6+8*ss(26.0,26.8,t)); a.gaze=(-6,2); u=(t-24.1)/4.6; cam(hd+V((-.12,-1.42+.42*u,-.02)),hd+V((.075,0,-.015+.0*u)),68,2.8,focus=1.28-.42*u,shake=.010,t=t)
    def post(t):
        e=ss(24.0,25.3,t); p=V((.335,-.46,1.17+.06*e+.010*sin(t*2))); 
        for o in lt: o.rotation_euler=(0,rad(5*sin(t*2.3)),rad(20)); o.location=p
        fo.location=p+V((0,0,.14)); fh.location=p+V((0,-.02,.13)); fire.energy=5.5*(1+.18*nz(t,3,9)+.1*nz(t,4,17))
elif shot=='i':
    z,=chars('nishi'); FOG['D']=20; area((-.7,-2.6,2.2),(0,-1,1.6),16,.4,(.5,.68,1)); area((.9,.6,2.2),(0,-.6,1.6),34,.5,(.40,.58,1)); rl=area((.5,-2.7,.9),(0,-1.4,1.6),7,.3,(1,.10,.05))
    def anim(t):
        u=ss(28.7,29.35,t)**1.3; z.place(0,.75-1.98*u,0); z.wind=.02; z.blinks=False; j=nz(t,5,14); z.head(8-14*u+3*j,16-20*u+6*nz(t,6,13),5*nz(t,8,12)); z.x(jawOpen=-.45+1.0*u,eyeWide=.2,mouthStretch=.1); 
        for s,x in(('L',1),('R',-1)): z.p('upperarm01.'+s,-62*u,10*x*u,0).p('lowerarm01.'+s,-25*u,0,-8*x*u)
        cam((.03,-2.05,1.62+.08*u),(0,0,1.60+.13*u),40,4,focus=max(.5,2.65-1.98*u),shake=.03,t=t*4)
setup(W,H,SPP,.75,TH); night(); fog_all()
if PL:
    c=SC.cycles; c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=1; c.transparent_max_bounces=10
    for o in SC.objects:
        if (o.type=='LIGHT' and o.data.type=='AREA') or (o.name.startswith(('Lantern','halo','beam')) and shot in 'hi') or (shot=='e' and o.name.startswith('beam')): o.hide_render=True
    anim(sum(SH[shot])/2); bpy.context.view_layer.update(); plate_cam(f'pl/{shot}.exr'); r=SC.render; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.filepath=f'pl/{shot}.exr'; bpy.ops.render.render(write_still=True); print(shot,'plate',round(time.time()-T0)); sys.exit()
backdrop(f'pl/{shot}.exr',dict(a=17,b=11,e=22).get(shot,8),860,1530,dict(i=.45,h=.6,c=.8,d=.8,f=.7,g=.7).get(shot,1),dict(a=0,b=1,e=0,i=2).get(shot,7))
print('built',round(time.time()-T0,1),flush=True)
a0,b0=SH[shot]
if ts=='all': L=[i for i in range(int(round(a0*FPS)),int(round(b0*FPS)))]; i0,m=map(int,PART.split('/')); L=L[i0*len(L)//m:(i0+1)*len(L)//m]; L=[(i/FPS,f'{OUT}/p1_{i:04d}.png') for i in L]
else: L=[(float(x),f'{OUT}/{shot}_{float(x):05.2f}.png') for x in ts.split(',')]
if os.environ.get('OPT'):
    c=SC.cycles; c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=1; c.transparent_max_bounces=8; c.denoising_prefilter='FAST'; c.denoising_quality='HIGH'; c.adaptive_threshold=.02
    if shot in 'cdfghi': # close shots: the plate already holds the ground
        for o in SC.objects:
            if o.name.split('.')[0] in('ground','road'): o.hide_render=True
    if shot in 'abe': # far shots: plain skin, faster and no light bleeding through thin skin
        for m_ in bpy.data.materials:
            for q_ in (m_.node_tree.nodes if m_.node_tree else []):
                if q_.type=='BSDF_PRINCIPLED': q_.inputs['Subsurface Weight'].default_value=0
    if shot not in 'abe': # more visible pores and fine wrinkles
        for m_ in bpy.data.materials:
            if 'skin' in m_.name and m_.node_tree:
                for q_ in m_.node_tree.nodes:
                    if q_.type=='BUMP': q_.inputs['Strength'].default_value=min(1,q_.inputs['Strength'].default_value*2.4)
    if 's' in os.environ['OPT']:
        for m_ in bpy.data.materials:
            for q_ in (m_.node_tree.nodes if m_.node_tree else []):
                if q_.type=='BSDF_PRINCIPLED' and 'skin' in m_.name: q_.subsurface_method='BURLEY'
cs=[v for v in list(globals().values()) if isinstance(v,Char)]
for t,f in L:
    if os.path.exists(f) and ts=='all': continue
    t1=time.time(); [c.reset() for c in cs]; ambers(t); anim(t); [c.ap(t) for c in cs]
    if 'post' in globals(): post(t)
    reface()
    t2=time.time()
    SC.render.filepath=f; bpy.ops.render.render(write_still=True); print(shot,t,round(t2-t1,1),round(time.time()-t2,1),flush=True)
