import sys,time; from hum import *
t0=time.time(); who=sys.argv[1]; W,Hh,SPP=(int(x) for x in sys.argv[2:5])
def n_(v): return v if v.length>1e-6 else V((0,0,-1))
def naina():
    sk='cutoff3d_indian_female_skin'; kw=dict(val=.80,sat=1.12,tint=(1,.86,.70),rough=.45,wrinkle=.15)
    h=human('naina',dict(gender=0,age=.52,muscle=.45,weight=.44,proportions=.8,height=.5),(.32,.48,.20),sk,
      [('head/head-oval',.6),('nose/nose-scale-vert-incr',.2),('nose/nose-hump-incr',.15),('nose/nose-point-down',.12),('nose/nose-scale-horiz-decr',.35),('eyes/*eye-scale-incr',.65),('eyes/*eye-corner2-up',.3),('eyes/*eye-epicanthus-out',.7),('mouth/mouth-upperlip-volume-incr',.35),('mouth/mouth-lowerlip-volume-incr',.35),('chin/chin-triangle',.25),('cheek/*cheek-bones-incr',.25),('torso/torso-scale-horiz-decr',.35)],
      brow='mindfront_eyebrows_10',skin_kw=kw)
    kajal(h,sk,kw); arms_down(h,38); recolor(h,'Eyebrows',(.006,.004,.003)); recolor(h,'Eyelashes',(.003,.002,.002))
    bl,lw,pl=saree(h,(.010,.085,.070),(.17,.012,.030))
    scalp_tint(h,(.012,.008,.007),.7)
    def st(p,s,r,sd):
        side=1 if r.x>=0 else -1
        if s<.15 and p.y<.055: return V((side*max(0,.7-s*7),.95,-.18-s*4.5))
        return V((-p.x*2,(.085-p.y)*6,-1))
    grow(h,[h.b,bl],st,n=18000,L=.55,layer=.013,clump=280,cl=.55); o=h.parts['naina_hair']; o.data.materials.clear(); o.data.materials.append(hair_mat('h1',1,.1,.27))
    g=jewel_mat('gold'); blk=jewel_mat('blk',(.01,.01,.01),0,.15); red=jewel_mat('red',(.30,.004,.010),.3,.2)
    keys(h,browInnerUp=.3,eyeWide=.05,jawOpen=.03,mouthSmile=.08)
    e=eyes_c(h); p=surf(h,0,e.z+.024); attach(h,ball(p,.0038,jewel_mat('bindi',(.30,.004,.008),0,.5)))
    v=[q for q in grp(h,'scalp') if abs(q.x)<.006]; fr=min(v,key=lambda q:q.y)
    for i in range(9): q=bvh([h.b]).find_nearest(fr+V((0,.0045*i,.0035*i)))[0]; attach(h,ball(q,.0024,jewel_mat('sind',(.45,.01,.005),0,.9)))
    jhumka(h,g); necklace(h,[blk,blk,g],drop=.155,pend=g,colliders=[h.b,bl]); bangles(h,[red,g,red])
    lp=sum(grp(h,'lips'),V((0,0,0)))/len(grp(h,'lips')); q=surf(h,.0135,lp.z+.024); attach(h,ball(q,.0016,g)); return h
def kabir():
    h=human('kabir',dict(gender=1,age=.56,muscle=.55,weight=.47,proportions=.65,height=.55),(.32,.46,.22),'middleage_asian_male',
      [('chin/chin-width-incr',.15),('nose/nose-hump-incr',.45),('nose/nose-width2-incr',.25),('mouth/mouth-lowerlip-volume-incr',.35),('mouth/mouth-upperlip-volume-incr',.2),('nose/nose-scale-vert-incr',.2),('eyebrows/eyebrows-trans-down',.15),('eyes/*eye-scale-incr',.55),('eyes/*eye-epicanthus-out',.6),('torso/torso-scale-horiz-decr',.3)],
      brow='mindfront_eyebrows_05',skin_kw=dict(val=.50,sat=1.15,tint=(1,.86,.70),rough=.5,wrinkle=.4))
    arms_down(h,38); recolor(h,'Eyebrows',(.006,.004,.003))
    t=garment(h,'tee',cloth_mat('tee',(.30,.26,.19),noisec=.15),lambda c:-.72<c.z<-.10-max(0,.05-abs(c.x))*1.5*(c.y<0) and abs(c.x)<.26,off=.006)
    k=garment(h,'jacket',cloth_mat('jacket',(.05,.022,.016),rough=.75,scale=500,bump=.5),lambda c:-.72<c.z<-.055 and abs(c.x)<.64 and (c.y>-.02 or abs(c.x)>.055+max(0,-c.z-.1)*.10),off=.0135,thick=.005,wr=.007); garment(h,'pants',cloth_mat('pants',(.012,.014,.020),rough=.8,scale=600),lambda c:-1.42<c.z<-.52 and abs(c.x)<.33,off=.0045,wr=.006)
    hm=hair_mat('h2',1,.05,.3)
    def st(p,s,r,sd):
        top=max(0,min(1,(r.z+.0)/.05)); return V((.55+.3*sd,.30-.35*sd,.25*top-9*s-1.3*(1-top)))+r.normalized()*(.45*top+.08)
    grow(h,[h.b],st,n=16000,L=.045,step=.0055,layer=.009,clump=600,cl=.5,jitter=.3,lenvar=.4,r0=.00012,lens=lambda p:.28+.72*max(0,min(1,(p.z-.012)/.035))); o=h.parts['kabir_hair']; o.data.materials.clear(); o.data.materials.append(hm)
    scalp_tint(h,(.010,.007,.006),.92); beard(h,hm,n=11000,L=.008); keys(h,browDown=.3,eyeSquint=.1,mouthFrown=.1); return h
def amma():
    h=human('amma',dict(gender=0,age=.97,muscle=.3,weight=.42,proportions=.4,height=.35),(.32,.46,.22),'onlytheghosts_old_eurasian_female',
      [('nose/nose-point-down',.4),('nose/nose-hump-incr',.35),('eyes/*eye-bag-incr',.6),('mouth/mouth-laugh-lines-in',.6),('cheek/*cheek-volume-decr',.6),('mouth/mouth-upperlip-volume-decr',.6)],
      brow='mindfront_eyebrows_13',skin_kw=dict(val=.56,sat=1.15,tint=(1,.85,.70),rough=.56,wrinkle=.8,pore=.2))
    arms_down(h,38); recolor(h,'Eyebrows',(.35,.33,.30)); k=garment(h,'blouse',cloth_mat('blouse',(.36,.33,.28)),lambda c:-.6<c.z<-.10 and abs(c.x)<.30,off=.007); skirt(h,zari(cloth_mat('alow',(.50,.47,.41),noisec=.15),'Z',.16,9,(.10,.012,.010),.01),-.36)
    def st(p,s,r,sd):
        side=1 if r.x>=0 else -1; return V((side*max(0,.35-s*3),1,-.25-s*2)) if p.y<.09 else V((-p.x*3,-.3,-1))
    grow(h,[h.b,k],st,n=15000,L=.20,layer=.008,clump=220,cl=.35,jitter=.45); o=h.parts['amma_hair']; o.data.materials.clear(); o.data.materials.append(hair_mat('h3',.09,.1,.4))
    scalp_tint(h,(.38,.35,.32),.75); top=head_info(h)[1]; nz=h.nz
    def sh(u,v):
        x=(u-.5)*1.3; sx=1 if x>0 else -1; ax=abs(x); R=.108; arc=R*pi/2; y=-.075+v*.62
        if ax<arc: px=sx*R*sin(ax/R); pz=R*cos(ax/R)-R
        else: q=ax-arc; px=sx*(R+min(.14,max(0,q-.10)*.9)+.006*sin(v*40)); pz=-R-q*.85
        bk=max(0,y-.10); return (px,top.y+.02+min(y,.10)+bk*.25,top.z+.022+pz-bk*.9-.10*max(0,-y-.02))
    drape(h,'pallu',cloth_mat('pal',(.50,.47,.41),noisec=.15,bump=.2),sh,60,40,[h.b],frames=34,mass=.25,bend=.12,push=[h.b,k,h.parts['Eyes']],pin=lambda u,v:v<.3 and abs(u-.5)<.05)
    zari(h.parts['pallu'].data.materials[0],'Z',.035,9,(.10,.012,.010),0.01); keys(h,browInnerUp=.2,eyeSquint=.3,mouthFrown=.2); return h
def nishi():
    def em(m,n,l,p,hs): hs.inputs['Saturation'].default_value=.1; hs.inputs['Value'].default_value=1.0
    h=human('nishi',dict(gender=0,age=.6,muscle=.35,weight=.12,proportions=.6,height=.75),(.32,.50,.18),'sohh_female_zombie_skin',
      [('cheek/*cheek-inner-decr',1),('cheek/*cheek-bones-incr',.9),('cheek/*cheek-volume-decr',.8),('eyes/*eye-push1-in',.5),('eyes/*eye-scale-incr',.6),('chin/chin-height-incr',.6),('head/head-scale-horiz-decr',.3),('neck/neck-scale-horiz-decr',.4)],
      eyes='ice',brow='eyebrow010',skin_kw=dict(val=.72,sat=.45,tint=(.84,.9,.92),rough=.4,wrinkle=.6,veins=.55,dirt=.5,sss=.06),eyemat=em)
    e=eyes_c(h); L=grp(h,'lips'); lc=sum(L,V((0,0,0)))/len(L); h.b.data.materials[0]=skin_mat('nishi_skin2','sohh_female_zombie_skin',val=.72,sat=.45,tint=(.84,.9,.92),rough=.4,wrinkle=.6,veins=.55,dirt=.5,sss=.06,spots=[(tuple(e),.034,(.06,.03,.05)),((-e.x,e.y,e.z),.034,(.06,.03,.05)),(tuple(lc),.034,(.16,.02,.025))])
    arms_down(h,40); k,lw,pl=saree(h,(.20,.006,.010),(.13,.006,.010),gold=(.34,.22,.08),torn=1,skin_waist=(-.38,-.515))
    def st(p,s,r,sd):
        side=1 if r.x>=0 else -1
        if r.y<-.02 and sd<.30 and s<.33: return V((side*(.10+.5*max(0,.055-abs(p.x))*9),-.55 if p.z>.0 else -.15,-.9))
        if s<.12: return V((side*.6,.15,-.8))
        return V((-side*max(0,abs(p.x)-.09)*3+.10*sin(s*26+sd*9),(-.16 if sd<.6 else .10),-1))
    grow(h,[h.b,k],st,n=17000,L=.72,step=.02,layer=.018,clump=120,cl=.88,jitter=.3,lenvar=.4,wet=.9,acc=None); o=h.parts['nishi_hair']; o.data.materials.clear(); o.data.materials.append(hair_mat('h4',1,0,.18))
    g=jewel_mat('oldgold',(.42,.27,.09),1,.45); jhumka(h,g); bangles(h,[jewel_mat('r',(.2,.004,.006),.2,.3),g])
    p=surf(h,0,e.z+.024); attach(h,ball(p,.0065,jewel_mat('bd',(.32,.004,.004),0,.6)))
    scalp_tint(h,(.01,.01,.012),.6); keys(h,jawOpen=.5,mouthSmile=.6,mouthStretch=.7,eyeWide=1,mouthUpperUp=.55,mouthLowerDown=.6,browInnerUp=.2); pose(h,'head',rx=9,ry=13); return h
h=globals()[who](); bpy.context.view_layer.update(); c=head_info(h)[1]; c=V((0,c.y-.03,c.z-.12)); print(who,'built',round(time.time()-t0,1),c)
pal=dict(naina=((1,.76,.55),(.42,.6,1)),kabir=((1,.76,.55),(.42,.6,1)),amma=((1,.66,.40),(.42,.58,1)),nishi=((.45,.6,1),(1,.12,.06)))[who]
full='-f' in sys.argv
if full: c=c+V((0,0,-.20))
area(c+V((-.75,-.85,.35)),c,(11 if who!='nishi' else 13)*(2.2 if full else 1),.35,pal[0]); area(c+V((.75,.55,.35)),c,16,.4,pal[1]); area(c+V((.6,-1.2,0)),c,3.2,1,pal[1])
SC.world=bpy.data.worlds.new('w'); SC.world.use_nodes=True; SC.world.node_tree.nodes['Background'].inputs[0].default_value=(.02,.03,.05,1); SC.world.node_tree.nodes['Background'].inputs[1].default_value=.12
camera(c+V((.22,-1.95,.05)),c+V((0,0,-.10)),68,9) if full else camera(c+V((.15,-1.03,.02)),c+V((0,0,-.05)),75,9)
if '-s' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=S+f'f2/{who}.blend')
tag='_x' if '-x' in sys.argv else ''
if full: tag+='_f'
if '-x' in sys.argv: keys(h,browInnerUp=1,eyeWide=1,jawOpen=.62,mouthStretch=.55,mouthLowerDown=.35,mouthFrown=.4,browOuterUp=.5,noseSneer=.3); pose(h,'head',rx=-6,ry=-7); bpy.context.view_layer.update()
render(S+f'f2/{who}{tag}.png',W,Hh,SPP,.4); print('done',round(time.time()-t0,1))
