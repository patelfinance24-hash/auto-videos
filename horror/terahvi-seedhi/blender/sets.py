from lib import *
RISE,RUN,NST=.17,.28,13
G={}
def img(name,f,rough=.8,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f if f[0]=='/' else __import__('os').path.abspath(f));b=nt.nodes['Principled BSDF']
    nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
    if emit: nt.links.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    return m
def note(f,parent):
    n=9;vs=[];fs=[]
    for j in range(n):
        for i in range(n): u,v=i/(n-1),j/(n-1); vs.append(((u-.5)*.2,.014*sin(u*5+v*3)-.02*(u-.5)**2*8,(v-.5)*.26))
    for j in range(n-1):
        for i in range(n-1): a=j*n+i; fs.append((a,a+1,a+n+1,a+n))
    o=mesh(vs,fs,'note',parent,img(f,f)); uv=o.data.uv_layers.new()
    for l in o.data.loops: i=l.vertex_index; uv.data[l.index].uv=(i%n/(n-1),i//n/(n-1))
    return o
def panes(o,w,h,nx,nz,fr,th=.05,arch=True):
    for i in range(nx+1): box(th if 0<i<nx else th*2.2,.08,h,(lerp(-w/2,w/2,i/nx),0,0),o,fr,bev=.008)
    for j in range(nz+1): box(w,.08,th if 0<j<nz else th*2.2,(0,0,lerp(-h/2,h/2,j/nz)),o,fr,bev=.008)
def hall():
    wood=mat('stair','#5B3420',.45,.35,9,wood=(.5,7,7),spec=.45,coat=.15); dark=mat('darkw','#2E1A11',.45,.3,10,wood=(7,7,.6),spec=.4); 
    wall=mat('wallp','#4C5A4A',.92,.25,5,var=.22); run=mat('runner','#7A1822',.95,.6,70,sheen=.4); rg=mat('runnerg','#B98A3A',.9,.5,70)
    g13=G['g13']=mat('g13','#FF2A12',.6,emit=0); 
    for i in range(1,NST+1):
        y=(i-.5)*RUN; z=i*RISE; m=wood if i<13 else mat('step13','#120C0C',.4,.6,16,spec=.5)
        box(1.8,RUN+.035,.05,(0,y-.012,z-.025),None,m,bev=.012); box(1.76,.03,RISE,(0,(i-1)*RUN+.01,z-RISE/2-.03),None,dark if i<13 else m,bev=0)
        if i<13: box(.86,RUN+.045,.012,(0,y-.015,z+.004),None,run,bev=.004); box(.86,.012,RISE-.05,(0,(i-1)*RUN-.032,z-RISE/2-.03),None,run,bev=0); [box(.05,RUN+.05,.014,(q*.40,y-.015,z+.005),None,rg,bev=.003) for q in(-1,1)]
        else:
            rnd=random.Random(8)
            sp=[]
            for q in range(9):
                x=-.8+q*.2; P=[(x,y-.14,z+.006)]; 
                for w in range(4): x+=rnd.uniform(-.07,.07); P.append((x,y-.14+(w+1)*.065,z+.006))
                sp.append(P)
            tube(sp,.007,None,g13,1); box(1.8,.014,.02,(0,y-.158,z-.02),None,g13,bev=0)
        box(1.7,.3,z,(0,y+.02,z/2-.06),None,dark,bev=0)
    H=14*RISE; box(4.2,3.2,.1,(.8,NST*RUN+1.62,H-.05),None,wood); box(4.2,.05,.3,(.8,NST*RUN+.03,H-.15),None,dark)
    # banister
    for i in range(1,NST+1):
        for k in(.25,.75): tube([[(.93,(i-1+k)*RUN,i*RISE-.03,1),(.93,(i-1+k)*RUN,i*RISE+.2,1.7),(.93,(i-1+k)*RUN,i*RISE+.42,.8),(.93,(i-1+k)*RUN,i*RISE+.66+k*RISE,1)]],.017,None,dark,2)
    tube([[(.93,-.15,.86),(.93,.1,.9),(.93,NST*RUN,NST*RISE+.80),(.93,NST*RUN+.15,NST*RISE+.95)]],.042,None,wood,4)
    for y,z in((-.15,0),(NST*RUN+.15,14*RISE)): box(.13,.13,1.0,(.93,y,z+.5),None,dark); ball(.1,(.93,y,z+1.08),None,wood)
    for i in range(9): tube([[(1.1+i*.2,NST*RUN+.12,H),(1.1+i*.2,NST*RUN+.12,H+.85)]],.017,None,dark,2)
    tube([[(.93,NST*RUN+.12,H+.86),(3,NST*RUN+.12,H+.86)]],.04,None,wood,3)
    box(.1,13,7,(-1.02,1,3.4),None,wall); box(.04,13,.16,(-.95,1,.08),None,dark); box(.03,7,.05,(-.96,-2.6,1.05),None,dark); box(.02,7,.95,(-.965,-2.6,.52),None,mat('wains','#3A2417',.5,.3,8,wood=(7,7,.6)))
    box(5,.1,7,(1.0,7.0,3.4),None,wall); box(.1,13,7,(3.4,1,3.4),None,wall); box(5,13,.1,(1,1,6.9),None,mat('ceil','#23201f',.9))
    # floor checker
    fm=mat('floor','#6B5A48',.35,spec=.5,coat=.2); nt=fm.node_tree; ch=nt.nodes.new('ShaderNodeTexChecker'); tc=nt.nodes.new('ShaderNodeTexCoord'); ch.inputs['Scale'].default_value=2.2; ch.inputs[1].default_value=(*hexc('#77654F'),1); ch.inputs[2].default_value=(*hexc('#2A2320'),1); nt.links.new(tc.outputs['Object'],ch.inputs[0]); nt.links.new(ch.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    box(6,14,.1,(1,1,-.05),None,fm,bev=0)
    box(5,.1,7,(1,-5.6,3.4),None,wall)
    for q in(-1,1): box(.62,.08,2.3,(.75+q*.32,-5.5,1.15),None,dark); ball(.04,(.75+q*.08,-5.42,1.1),None,mat('gold','#D9A441',.3,spec=.8))
    G['g14']=mat('g14','#FF2A12',.6,emit=0); box(1.8,.03,.03,(0,NST*RUN+.0,14*RISE-.01),None,G['g14'],bev=0)
    # window above landing
    W=empty('win',None,(0,6.93,4.25)); G['pane']=mat('paneH','#6F9BE8',.5,emit=2.2); box(1.5,.03,2.6,(0,.03,0),W,G['pane'],bev=0); panes(W,1.5,2.6,3,5,mat('wframe','#1A110C',.6))
    cur=mat('curtain','#4A1420',.95,.4,40,sheen=.4)
    for q in(-1,1):
        vs=[];fs=[]; n=20
        for j in range(8):
            for i in range(n): x=i/(n-1)*.5; vs.append((q*(.62+x*(1+.25*sin(j*.45))),-.12+.05*sin(i*1.9),1.45-j*.46))
        for j in range(7):
            for i in range(n-1): a=j*n+i; fs.append((a,a+1,a+n+1,a+n))
        mesh(vs,fs,'cur',W,cur)
    # portrait of Dadi
    P=empty('port',None,(-.955,.75,2.05)); P.rotation_euler=(0,0,rad(90)); gold=mat('gframe','#A87A2C',.35,.4,30,spec=.7); G['port']=P
    box(.62,.03,.8,(0,0,0),P,mat('canvas','#2B3530',.9,.3,20,var=.3)); 
    for q in(-1,1): box(.07,.07,.92,(q*.34,-.02,0),P,gold); box(.72,.07,.07,(0,-.02,q*.43),P,gold)
    sk=mat('pskin','#A87350',.8); wh=mat('phair','#C9C6C0',.8,.4,40); 
    ball(.17,(0,-.02,-.26),P,mat('psari','#D9D2C2',.9,.3,40),(1.4,.12,.9)); ball(.17,(0,-.015,.1),P,wh,(1,.12,1.05)); ball(.135,(0,-.035,.06),P,sk,(1,.12,1.15)); tube([[(0,-.02,-.05),(0,-.02,-.2)]],.05,P,sk)
    for q in(-1,1): ball(.022,(q*.05,-.052,.09),P,mat('peye','#0B0B0B',.2),(1,.3,1)); tube([[(q*.05+.036*cos(t),-.056,.09+.036*sin(t)) for t in [2*pi*i/14 for i in range(14)]]],.004,P,gold,2,True)
    tube([[(-.05,-.053,-.015),(0,-.055,-.03),(.05,-.053,-.015)]],.005,P,mat('plip','#5A2A20'))
    # clock & table lamp
    C=empty('clock',None,(2.2,3.2,0)); 
    K=empty('gc',None,(-.72,-1.6,0)); box(.4,.42,1.9,(0,0,.95),K,dark,bev=.03); box(.46,.48,.1,(0,0,1.93),K,wood); box(.46,.5,.12,(0,0,.06),K,wood)
    fc=cap(.17,rad(89),K,mat('cface','#E8DCC0',.5,emit=.15)); fc.location=(.215,0,1.6); fc.rotation_euler=(0,0,rad(90)); fc.scale=(1,.06,1)
    tube([[(.245,0,1.6),(.245,.085,1.6)],[(.245,0,1.6),(.245,.0,1.735)]]+[[(.24,.15*sin(i*pi/6),1.6+.15*cos(i*pi/6)),(.24,.135*sin(i*pi/6),1.6+.135*cos(i*pi/6))] for i in range(12)],.006,K,mat('btn','#111111',.2))
    # hall lamp
    T=empty('tl',None,(1.9,.6,0)); box(.5,.5,.05,(0,0,.75),T,wood); [box(.05,.05,.75,(a*.2,b*.2,.37),T,dark) for a in(-1,1) for b in(-1,1)]
    G['shade1']=mat('lampsh','#FFB766',.8,emit=5); lathe([(.92,.13),(1.0,.12),(1.14,.08)],T,G['shade1'],1,20); lathe([(.77,.06),(.8,.05),(.85,.02),(.93,.015)],T,gold,1,16)
    L=G['hall']={}
    L['lamp']=point((1.75,.3,1.25),34,(1,.62,.3),.12); L['moon']=area((0,6.6,4.6),(0,0,.6),170,(.42,.6,1),1.6); L['key']=area((.9,-3.6,3.6),(0,.6,1),45,(1,.72,.45),1.0)
    L['fill']=area((2.9,-1.5,2.8),(0,1,1.2),22,(.4,.55,1),1.5); L['red']=point((0,NST*RUN-.12,NST*RISE+.25),0,(1,.1,.04),.15); L['sun']=area((2.9,-1.0,5.2),(0,1.2,.6),0,(1,.82,.55),1.2); L['rimT']=area((1.3,5.6,4.9),(0,3.4,3.0),0,(.45,.65,1),.8)
    d=mat('dust','#FFE2B0',.5,emit=1.4); r=random.Random(9); G['dust']=[]
    for i in range(46):
        p=(r.uniform(-.8,1.6),r.uniform(-1.6,4),r.uniform(.6,3.8)); G['dust'].append((ball(r.uniform(.0018,.0038),p,None,d,seg=6),p,r.random()*6))
def bedroom():
    O=empty('bed',None,(20,0,0)); wall=mat('bwall','#47536B',.92,.25,5,var=.2); fl=mat('bfloor','#5A3A26',.5,.3,7,wood=(7,.5,7),spec=.4); dk=mat('darkw'); wd=mat('bwood','#6A3D22',.45,.3,9,wood=(.5,7,7),spec=.4)
    box(4.3,6,.1,(0,-1,-.05),O,fl,bev=0); box(4.3,.1,3,(0,2.05,1.5),O,wall,bev=0); box(.1,6,3,(-2.05,-1,1.5),O,wall,bev=0); box(4.3,6,.1,(0,-1,3.05),O,mat('ceil'),bev=0); box(4.2,.03,.14,(0,1.99,.07),O,dk,bev=0)
    # right wall with door opening y -.2...75
    box(.1,3.8,3,(2.05,-2.1,1.5),O,wall,bev=0); box(.1,1.25,3,(2.05,1.4,1.5),O,wall,bev=0); box(.1,1,.95,(2.05,.28,2.55),O,wall,bev=0)
    for y in(-.24,.80): box(.16,.09,2.1,(2.03,y,1.05),O,dk)
    box(.16,1.13,.1,(2.03,.28,2.12),O,dk)
    D=G['door']=empty('door',O,(2.02,.75,0)); box(.05,.93,2.05,(0,-.475,1.03),D,wd,bev=.01)
    for z in(.55,1.45): box(.02,.62,.68,(-.03,-.475,z),D,dk,bev=.012)
    ball(.036,(-.065,-.85,1.0),D,mat('gold','#D9A441',.3,spec=.8)); box(.012,.07,.2,(-.03,-.85,1.0),D,mat('gold'))
    # corridor
    box(3,3,.1,(3.6,.3,-.05),O,fl,bev=0); box(.1,3,3,(5.0,.3,1.5),O,wall,bev=0); box(3,.1,3,(3.6,1.8,1.5),O,wall,bev=0); box(3,.1,3,(3.6,-1.2,1.5),O,wall,bev=0)
    # bed
    box(1.55,.09,1.15,(-1.05,1.93,.57),O,wd,bev=.03); [ball(.07,(-1.05+q*.76,1.93,1.18),O,wd) for q in(-1,1)]; box(1.5,2.1,.28,(-1.05,.85,.24),O,wd,bev=.02); box(1.44,2.05,.2,(-1.05,.87,.42),O,mat('sheet','#C9BFA9',.9,.3,30),bev=.06)
    box(1.55,.07,.75,(-1.05,-.2,.37),O,wd,bev=.03)
    for q in(-1,1): ball(.3,(-1.05+q*.36,1.72,.62),O,mat('pillow','#D8D0BE',.95,.3,30),(1,.42,.55),rot=(-.5,0,0))
    vs=[];fs=[];nx,ny=34,26; r=random.Random(3)
    for j in range(ny):
        for i in range(nx):
            u=i/(nx-1)*2-1; v=j/(ny-1); y=lerp(-.17,1.32,v); e=max(0,abs(u)-.86)/.14
            z=.545+.10*sm((v-.45)/.45)*(1-.45*sm((abs(abs(u)-.42)-.2)/.3))+.018*sin(u*9+v*7)+.014*sin(v*17-u*5)-e*.26; vs.append((-1.05+u*.79,y,z))
    for j in range(ny-1):
        for i in range(nx-1): a=j*nx+i; fs.append((a,a+1,a+nx+1,a+nx))
    bl=mesh(vs,fs,'blanket',O,mat('quilt','#7C2F3E',.95,.55,22,stripes=('#B07A34',20,.86),sheen=.5)); md=bl.modifiers.new('s','SOLIDIFY'); md.thickness=.03
    # rug, wardrobe, side table
    lathe([(0,.85),(.012,.85),(.014,.80)],O,mat('rug','#2F5A5E',.95,.6,40),.72,48,loc=(.55,-.75,0)); lathe([(.012,.62),(.018,.62),(.019,.58)],O,mat('rug2','#C08C3E',.95,.6,40),.70,48,loc=(.55,-.75,0))
    box(1.0,.5,2.15,(1.25,1.75,1.08),O,wd,bev=.03); [box(.44,.02,1.9,(1.25+q*.235,1.49,1.1),O,dk,bev=.015) for q in(-1,1)]; [ball(.022,(1.25+q*.04,1.46,1.1),O,mat('gold')) for q in(-1,1)]
    box(.42,.4,.5,(.12,1.72,.25),O,wd,bev=.02); lathe([(.5,.06),(.54,.045),(.6,.02),(.7,.015)],O,mat('gold'),1,16,loc=(.12,1.7,0)); G['shade2']=mat('lampsh2','#FFB766',.8,emit=5); lathe([(.68,.15),(.78,.13),(.92,.09)],O,G['shade2'],1,20,loc=(.12,1.7,0))
    W=empty('bwin',O,(-1.99,-.75,1.65)); W.rotation_euler=(0,0,rad(90)); box(1.0,.02,1.3,(0,.03,0),W,mat('paneB','#6F9BE8',.5,emit=2.4),bev=0); panes(W,1.0,1.3,2,3,mat('wframe'))
    # toys
    for i,(x,y,c) in enumerate(((-.05,-.35,'#C2412D'),(.08,-.28,'#2F6FA8'),(.02,-.33,'#D9A22B'))): box(.11,.11,.11,(x,y,.055 if i<2 else .165),O,mat('toy%d'%i,c,.6),rot=(0,0,i*.6))
    ball(.11,(1.55,-1.2,.11),O,mat('btoy','#B8323A',.4,stripes=('#E8DDC0',40,.5)))
    B=lambda x,y,z:(20+x,y,z); L=G['bedroom']={}
    L['lamp']=point(B(.12,1.42,.98),26,(1,.60,.28),.13); L['moon']=area(B(-1.85,-.75,1.75),B(.9,.1,.6),42,(.42,.6,1),.9); L['key']=area(B(.7,-2.6,2.5),B(-.3,.8,.8),30,(1,.74,.5),1.1)
    L['cor']=area(B(4.6,.3,2.4),B(1.0,.2,.7),60,(.45,.68,1),.7); L['rim']=area(B(1.3,1.2,2.8),B(.3,-.3,.8),14,(.5,.66,1),.8); L['red']=point(B(1.0,.2,2.2),0,(1,.1,.05),.3)
def exterior():
    O=empty('ext',None,(200,0,0)); st=mat('stone','#5A5B6A',.9,.5,4,var=.3); dk=mat('stone2','#33343F',.9,.4,5); G['wlit']=wl=mat('wlit','#FF8A28',.6,emit=2.2); wd=mat('wdark','#0E1420',.3)
    box(5.2,2.6,2.4,(0,0,1.2),O,st,bev=.04); box(3.0,2.4,1.9,(0,.1,3.3),O,st,bev=.04); box(1.3,1.5,1.5,(0,.1,5.0),O,st,bev=.04)
    for z,w,d in((2.45,5.5,2.9),(4.28,3.3,2.7),(5.78,1.55,1.75)): box(w,d,.12,(0,.05,z),O,dk,bev=.02)
    dome=[(0,.62),(.12,.68),(.35,.62),(.62,.38),(.85,.12),(1.05,.02)]
    lathe(dome,O,dk,1,28,loc=(0,.1,5.82)); tube([[(0,.1,6.8,1),(0,.1,7.25,.2)]],.03,O,dk)
    for x in(-2.35,2.35): lathe([(0,.5),(2.6,.46),(3.6,.44)],O,st,1,20,loc=(x,-.9,0)); lathe([(0,.52),(.1,.56),(.3,.5),(.55,.28),(.8,.03)],O,dk,1,24,loc=(x,-.9,3.6))
    def win(x,y,z,w,h,m):
        vs=[(-w,0,0),(w,0,0),(w,0,h)]+[(w*cos(t),0,h+w*1.2*sin(t)) for t in [pi*i/10 for i in range(1,10)]]+[(-w,0,h)]
        mesh(vs,[tuple(range(len(vs)))],'w',O,m,False,(x,y,z)); tube([[(v[0]*1.12,v[1]-.02,v[2]*1.04) for v in vs]],.035,O,dk,2,True); tube([[(0,-.02,0),(0,-.02,h+w)],[(-w,-.02,h*.6),(w,-.02,h*.6)]],.018,O,dk,1)
    for i,x in enumerate((-1.5,-.75,.75,1.5)): win(x,-1.32,1.0,.2,.6,wl if i in(1,) else wd)
    for i,x in enumerate((-.9,0,.9)): win(x,-1.12,2.85,.2,.65,wl if i==2 else wd)
    G['topwin']=mat('topw','#FF1808',.6,emit=2.0); win(0,-.67,4.6,.2,.5,G['topwin'])
    win(0,-1.36,0,.36,.95,mat('edoor','#3A1D10',.6)); [box(1.1+.35*i,.3,.12,(0,-1.5-.28*i,.18-.12*i+.0),O,dk) for i in range(2)]
    vs=[];fs=[];n=30
    for j in range(n):
        for i in range(n): x=(i/(n-1)-.5)*26; y=(j/(n-1))*22-9; vs.append((x,y,-.05-.02*(max(0,-y-1.6))**1.5+.12*sin(x*1.3+y)*sin(y*.9) if y<-1.6 or abs(x)>3 else -.05))
    for j in range(n-1):
        for i in range(n-1): a=j*n+i; fs.append((a,a+1,a+n+1,a+n))
    mesh(vs,fs,'ground',O,mat('grass','#28302A',.95,.6,8,var=.3))
    pt=mat('path','#6B6152',.9,.5,6); [ball(.22+.02*(i%3),(.12*sin(i*1.7),-2.0-i*.42,-.06-.02*max(0,i*.42+.4)**1.5),O,pt,(1.4,.8,.15)) for i in range(10)]
    tr=mat('tree','#0C0B0D',.9,.4,10); r=random.Random(12); sp=[]
    def br(p,d,L,w,k):
        q=[(*p,w)]; c=V(p)
        for i in range(5): d=(d+V((r.uniform(-.28,.28),r.uniform(-.2,.2),r.uniform(-.08,.16)))).normalized(); c=c+d*L/5; q.append((*c,w*(1-.12*(i+1))))
        sp.append(q)
        if k:
            for _ in range(3): i=r.randint(2,5); e=(d+V((r.uniform(-1,1),r.uniform(-.5,.5),r.uniform(-.1,.7)))).normalized(); br(q[i][:3],e,L*.62,w*.5,k-1)
    for x,y,h in((-3.3,-3.2,2.6),(3.4,-2.6,2.9),(-4.6,.5,3.4),(4.9,1.4,3.4),(2.4,-5.3,1.6)): br((x,y,-.3),V((-.12*x/abs(x),0,1)),h,1,3)
    tube(sp,.12,O,tr,1)
    G['moonm']=mat('moonm','#F6EBCB',.8,emit=2.6); G['moon']=ball(2.1,(5.2,22,15),O,G['moonm'],seg=40)
    G['sky']=mat('sky','#0B1530',1,emit=.55); ball(40,(0,0,0),O,G['sky'],seg=32)
    fg=mat('fog','#7F93BE',1,emit=.16); nt=fg.node_tree; b=nt.nodes['Principled BSDF']; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; mt=nt.nodes.new('ShaderNodeMath'); mt.operation='SUBTRACT'; mt.inputs[0].default_value=1; nt.links.new(lw.outputs[1],mt.inputs[1]); p2=nt.nodes.new('ShaderNodeMath'); p2.operation='POWER'; p2.inputs[1].default_value=2.4; nt.links.new(mt.outputs[0],p2.inputs[0]); p3=nt.nodes.new('ShaderNodeMath'); p3.operation='MULTIPLY'; p3.inputs[1].default_value=.42; nt.links.new(p2.outputs[0],p3.inputs[0]); nt.links.new(p3.outputs[0],b.inputs['Alpha'])
    G['fog']=[(ball(1,(x,y,z),O,fg,(sx,sx*.4,sz),seg=20),x) for x,y,z,sx,sz in((-2.5,-2.6,.1,2.6,.45),(2.6,-3.2,0,2.8,.5),(0,-4.6,-.3,3,.45),(-3.5,-5.5,-.4,2.5,.5),(3.2,-6,-.5,2.4,.5))]
    L=G['exterior']={}; E=lambda x,y,z:(200+x,y,z)
    L['moon']=area(E(6,9,10),E(0,0,2.5),2600,(.5,.66,1),2); L['key']=area(E(-6,-8,6),E(0,0,2),420,(.45,.55,.95),3); L['win']=point(E(-.75,-2.0,1.3),18,(1,.6,.25),.2); L['sun']=area(E(-7,-9,9),E(0,0,2),0,(1,.82,.58),2)
def lights(which,**ov):
    base=dict(hall=dict(lamp=34,moon=170,key=45,fill=22,red=0,sun=0,rimT=0),bedroom=dict(lamp=26,moon=42,key=30,cor=60,rim=14,red=0),exterior=dict(moon=2600,key=420,win=18,sun=0))
    for s in base:
        if s not in G: continue
        for k,l in G[s].items():
            e=ov.get(k,base[s][k]) if s==which else 0
            if l.data.energy!=e: l.data.energy=e
            h=e<=0
            if l.hide_render!=h: l.hide_render=h
def build(which=('hall','bedroom','exterior')):
    mat('darkw','#2E1A11',.45,.3,10,wood=(7,7,.6),spec=.4); mat('ceil','#23201f',.9); mat('wframe','#1A110C',.6); mat('gold','#D9A441',.3,spec=.8)
    for w in which: globals()[w]()
