from house import *
S={}
def shot(k,a,b):
    def d(f): S[k]=(a,b,f); return f
    return d
def look(a,b,t,x,y): return x+(y-x)*ss(a,b,t)
# ---------------- PART 2: the rule
@shot('2a',0,3.6)
def _():
    h=house(); n,a=C('naina','amma'); h.E=55; area((-.6,-2.6,2.3),(0,1,1.1),22,1.2,(1,.72,.46)); h.move((-.98,1.45,.545))
    def anim(t):
        n.place(-.45,.75,look(.6,2.0,t,150,18)); hug(n,1,t); n.head(5,0,-12+10*sin(t*1.3)); n.x(browInnerUp=.6,eyeWide=.3,jawOpen=.05)
        a.place(.42,1.72,look(1.6,2.7,t,172,22)); w=ss(.1,.6,t)*(1-ss(1.3,1.9,t)); a.p('upperarm01.R',-52*w,0,18*w).p('lowerarm01.R',-38*w); a.head(4,0,6)
        h.bolt.location.x=look(.7,1.2,t,-.66,-.80); h.flick(t); u=t/3.6; cam((.15-.1*u,-2.75+.5*u,1.45),(.0,1.2,1.22),38,4,shake=.012,t=t)
    anim.wide=True; anim.db=2; return anim
def ammacu(line,at,t0,t1,side,face,cx,mood,z=.0,lens=70,d=1.15):
    h=house(); a=C('amma'); a.place(-.25,.5,face); hd=V((-.25,.46,1.42)); a.say(line,at); key(hd,side,8.5,13,1.1); h.E=26
    def anim(t):
        u=(t-t0)/(t1-t0); mood(a,t,u); h.flick(t); cam(hd+V((cx,-d+.16*u,-.01)),hd+V((0,0,-.035+z)),lens,3,shake=.008,t=t)
    return h,a,anim
@shot('2b',3.6,8.2)
def _():
    def m(a,t,u): a.x(browDown=.35,eyeWide=.12,noseSneer=.1); a.head(3,0,-6+14*ss(5.6,6.4,t)); a.gaze=(-5+8*ss(5.5,6,t),0)
    return ammacu('2B1',3.85,3.6,8.2,-1,-8,-.14,m)[2]
@shot('2c',8.2,12.1)
def _():
    h=house(); n,a=C('naina','amma'); n.place(-.50,.58,34); a.place(.16,.62,-34); a.say('2B2',8.35); hd=V((-.2,.5,1.42)); key(hd,-1,17,20,2.2); h.E=40
    def anim(t):
        u=(t-8.2)/3.9; hug(n,1,t); n.x(browInnerUp=.7,eyeWide=.3,jawOpen=.06); n.head(-1,0,10); n.gaze=(6,-2); a.x(browDown=.3,eyeWide=.2); a.head(-4,0,-8); a.gaze=(-6,3); w=ss(9.4,9.8,t)*(1-ss(11.2,11.8,t)); a.p('upperarm01.R',-38*w,0,8*w).p('lowerarm01.R',-72*w,0,10*w)
        for f in(4,5):
            for j in(1,2,3): a.p(f'finger{f}-{j}.R',0,-60*w,0)
        h.flick(t); cam((.05-.12*u,-1.55+.15*u,1.42),(-.17,.6,1.30),40,3,shake=.01,t=t)
    anim.wide=True; return anim
@shot('2d',12.1,15.6)
def _():
    h,a,anim0=ammacu('2B2',8.35,12.1,15.6,-1,4,.06,lambda a,t,u:(a.x(browDown=.3,eyeWide=.35),a.head(5,0,-2),setattr(a,'gaze',(0,1))),lens=74,d=.98); return anim0
def nainacu(lines,t0,t1,side,face,cx,mood,lens=68,d=1.1,arms=True,y=.5,x=-.1,zoom=.14,**k):
    h=house(**k); n=C('naina'); n.place(x,y,face); hd=V((x,y-.03,1.52)); [n.say(l,a) for l,a in lines]; key(hd,side,8.5,13,1.2); h.E=26
    def anim(t):
        u=(t-t0)/(t1-t0); (hug(n,.9,t) if arms else 0); mood(n,t,u); h.flick(t); cam(hd+V((cx,-d+zoom*u,0)),hd+V((0,0,-.045)),lens,3,shake=.008,t=t)
    return h,n,anim
@shot('2e',15.6,19.5)
def _():
    def m(n,t,u): n.x(browInnerUp=.85,eyeWide=.3,mouthFrown=.3); n.head(4-3*u,0,6-10*ss(17,17.8,t)); n.gaze=(6-4*u,-4+4*ss(17.2,17.6,t))
    return nainacu([('2A1',15.75)],15.6,19.5,-1,10,.10,m)[2]
@shot('2f',19.5,25.2)
def _():
    h,a,an=ammacu('2B3',21.5,19.5,25.2,-1,0,.0,lambda a,t,u:(a.x(eyeWide=.15+.55*ss(19.8,20.4,t),browInnerUp=.6*ss(19.8,20.4,t),jawOpen=.10*ss(19.9,20.4,t)*(1-ss(21.2,21.5,t)),browDown=.2),a.head(6-4*ss(20,20.6,t),0,4),setattr(a,'gaze',(2,0))),d=1.12)
    ls=[o for o in SC.objects if o.type=='LIGHT' and o.name.startswith('A')]; e0=[o.data.energy for o in ls]
    def anim(t):
        an(t); k=1-.72*max(0,nz(t,31,11)+.25)*ss(20.4,20.7,t)*(1-ss(22.0,22.6,t)); 
        for o,e in zip(ls[:1],e0): o.data.energy=e*max(.18,k)
        h.flick(t,max(.15,k))
    return anim
@shot('2g',25.2,27.7)
def _():
    h=house(); h.E=48; area((-.8,-.6,1.9),(.6,2.2,1.2),9,.6,FIRE); K=(25.45,26.15,26.85)
    def anim(t):
        q=knock(t,K); h.set(.9*q); h.flick(t); h.bolt.location.z=1.18+.012*q; u=(t-25.2)/2.5; cam((.10+.1*u,.35+.22*u,1.30),(.62,2.2,1.18),42,4,shake=.006+.02*abs(q),t=t)
    anim.db=2; return anim
@shot('2h',27.7,30)
def _():
    def m(n,t,u): k=ss(28.4,29.0,t); n.x(browInnerUp=.9,eyeWide=.35+.5*k,jawOpen=.10+.22*k,mouthStretch=.25*k); n.head(-2,0,52-50*k); n.gaze=(14-12*k,0)
    return nainacu([],27.7,30,-1,6,-.05,m,d=1.0,zoom=.26,x=.3,y=1.2)[2]
# ---------------- PART 3: who is at the door
def atdoor(t0,t1,lines,mood,cx=.12,d=1.2,zoom=.12,lens=62,side=-1,tz=-.05):
    return nainacu(lines,t0,t1,side,0,cx,mood,lens=lens,d=d,zoom=zoom,x=.55,y=1.93)
def nofloorshadow(h,k):
    """k keeps his own shading but casts no moon shadow on the ground outside: the ground gets its own copy of the moon that ignores him"""
    g=bpy.data.objects['ground']; m=h.moon; c=bpy.data.collections
    a=c.new('moon_not_ground'); a.objects.link(g); a.collection_objects[0].light_linking.link_state='EXCLUDE'
    b=c.new('moon_ground'); b.objects.link(g)
    n=c.new('moon_ignore'); [n.objects.link(o) for o in k.obs]
    for x in n.collection_objects: x.light_linking.link_state='EXCLUDE'
    d=m.copy(); d.data=m.data; SC.collection.objects.link(d)
    m.light_linking.receiver_collection=a; d.light_linking.receiver_collection=b; d.light_linking.blocker_collection=n
@shot('3a',0,4.0)
def _():
    h=house(); n,a=C('naina','amma'); h.E=55; area((-.6,-2.6,2.3),(0,1,1.1),20,1.2,(1,.72,.46)); area((.1,.3,1.9),(.55,1.9,1.4),7,.4,FIRE); n.say('3A1',1.5); n.place(.58,1.93,4); a.place(-.62,.95,-62)
    def anim(t):
        u=t/4; hug(n,.9,t); n.x(browInnerUp=.8,eyeWide=.45); n.head(0,0,24-14*u); n.gaze=(10,0); a.x(browDown=.3); a.head(2,0,-6); h.flick(t); cam((.10+.1*u,-1.35+.75*u,1.40),(.30+.15*u,1.7,1.30),44,4,shake=.012,t=t)
    anim.wide=True; anim.db=2; return anim
@shot('3b',4.0,7.7)
def _():
    h=house(props=False); h.E=30; h.moon.data.energy=230; k=C('kabir'); k.place(.60,3.05,0,-.06); area((-.4,.2,.9),(.6,2.2,.2),3,.5,FIRE)
    nofloorshadow(h,k)
    for o in SC.objects:
        if o.name.startswith('plank'): o.scale.z=.955; o.location.z=1.075
    def anim(t):
        u=(t-4)/3.7; h.flick(t); q=.5*sin(t*2); k.p('upperleg01.L',q); s=ss(5.4,6.2,t); k.place(.60-.10*s,3.05-.45*s,0,-.06); cam((.50,.95+.14*u,.13),(.60,2.2,.10-.01*u),44,3,shake=.005,t=t)
    anim.wide=True; anim.db=2; return anim
@shot('3c',7.7,11.2)
def _():
    def m(n,t,u): n.x(browInnerUp=.9,eyeWide=.4,mouthFrown=.25,eyeSquint=.1); n.head(-3,3,18-8*ss(9.6,10.4,t)); n.gaze=(12-10*ss(9.4,9.9,t),2)
    return atdoor(7.7,11.2,[('3A2',7.8)],m)[2]
@shot('3d',11.2,14.2)
def _():
    def m(a,t,u): s=ss(12.3,13.6,t); a.x(eyeSquint=.15,mouthSmile=.42*s,browDown=.25); a.head(6,0,-10+4*u); a.gaze=(-6+5*s,2)
    return ammacu('2B1',-30,11.2,14.2,1,-6,.10,m,d=1.12)[2]
@shot('3e',14.2,18.4)
def _():
    def m(n,t,u): k=ss(16.3,16.8,t); n.x(browInnerUp=.7+.3*k,eyeWide=.25+.4*k,jawOpen=.03+.14*k,mouthFrown=.3*(1-k)); n.head(-2,0,-6+20*k); n.gaze=(-4+14*k,0); n.blinks=t>16.4 or t<14.9; n.x(eyeBlinkLeft=ss(14.9,15.3,t)*(1-ss(16.2,16.4,t)),eyeBlinkRight=ss(14.9,15.3,t)*(1-ss(16.2,16.4,t)))
    return atdoor(14.2,18.4,[],m,cx=-.06,d=1.0,zoom=.24,lens=66)[2]
@shot('3f',18.4,22.7)
def _():
    def m(n,t,u): n.x(browInnerUp=.55,mouthSmile=.45*ss(18.6,19.2,t),eyeWide=.3,cheekSquint=.2); n.head(-4,0,-16+6*sin(t*2.6)); n.gaze=(-10,0)
    return atdoor(18.4,22.7,[('3A3',18.45)],m,cx=-.18,d=1.3,zoom=.1)[2]
@shot('3g',22.7,26.2)
def _():
    h=house(); n,k=C('naina','kabir'); wet(k); h.moon.data.energy=620; h.E=30; n.place(-.02,1.25,160); k.place(.62,3.62,-4,-.06);
    nofloorshadow(h,k)
    area((-.6,-.8,2.2),(.3,1.2,1.2),9,.8,FIRE)
    def anim(t):
        h.bolt.location.x=look(22.7,23.0,t,-.80,-.62); h.set(100*ss(23.0,25.2,t)); h.flick(t,1-.5*ss(23.6,25,t)); w=1-ss(23.4,24.2,t); n.p('upperarm01.R',-60*w,0,-14*w).p('lowerarm01.R',-20*w); n.head(-3,0,-4); n.x(eyeWide=.3); k.head(10-8*ss(25,26,t),0,0); k.gaze=(0,4); k.x(mouthSmile=.5); u=(t-22.7)/3.5; cam((.42-.02*u,-.95+.35*u,1.52),(.46,2.2,1.32),42,4,shake=.01,t=t)
    anim.wide=True; anim.db=2; return anim
@shot('3h',26.2,28.2)
def _():
    h=house(100); k=C('kabir'); wet(k); k.place(.6,2.35,0); hd=V((.6,2.32,1.62)); key(hd,-1,7,22,2.0); h.E=16
    def anim(t):
        u=(t-26.2)/2; k.blinks=False; k.head(9-3*u,4*u,0); k.gaze=(0,7); k.x(mouthSmile=.35+.4*u,eyeWide=.2,browDown=.15); h.flick(t); cam(hd+V((-.05,-1.22+.16*u,.02)),hd+V((0,0,-.04)),68,3,shake=.006,t=t)
    return anim
@shot('3i',28.2,30)
def _():
    h=house(100,props=False); n,k=C('naina','kabir'); wet(k); n.place(.13,1.42,160); k.place(.80,1.50,-8); h.E=2.2; h.move((-1.6,-.6,.02)); h.moon.data.energy=30; spot((.45,2.14,1.98),(.45,.45,0),420,105,(.62,.76,1),.4,.012); area((.4,-1.4,2.2),(.4,1.2,.4),6,1.2,FIRE)
    for o in k.obs: o.visible_shadow=False
    def anim(t): u=(t-28.2)/1.8; h.flick(t); cam((.44,-1.75+.15*u,1.75-.08*u),(.44,1.0,.22+.03*u),40,5,shake=.008,t=t)
    anim.wide=True; anim.db=1; return anim
# ---------------- PART 4: two Kabirs
def kabircu(t0,t1,lines,mood,face=0,cx=-.05,d=1.2,zoom=.14,lens=68,side=-1,warm=7,E=14):
    h=house(100); k=C('kabir'); wet(k); k.place(.6,2.30,face); hd=V((.6,2.27,1.62)); [k.say(l,a) for l,a in lines]; key(hd,side,warm,22,2.0); h.E=E
    def anim(t):
        u=(t-t0)/(t1-t0); k.blinks=False; mood(k,t,u); h.flick(t); cam(hd+V((cx,-d+zoom*u,.02)),hd+V((0,0,-.045)),lens,3,shake=.006,t=t)
    return h,k,anim
@shot('4a',0,4.2)
def _():
    h=house(100); n,k=C('naina','kabir'); wet(k); h.E=52; n.place(-.28,.95,140); k.place(.58,1.92,-24); k.say('4Z1',.5); area((-.7,-.8,2.2),(.4,1.6,1.4),16,.7,FIRE); h.moon.data.energy=420
    def anim(t):
        u=t/4.2; k.blinks=False; k.x(mouthSmile=.4,browDown=.1); k.head(4,5*u,-4); k.gaze=(-4,2); w=ss(2.0,2.8,t); k.p('upperarm01.R',-34*w,0,6*w).p('lowerarm01.R',-34*w,0,0); n.head(-4,0,4); n.x(browInnerUp=.5); h.flick(t); cam((-.62+.14*u,-.72+.18*u,1.56),(.34,1.75,1.36),40,4,shake=.01,t=t)
    anim.wide=True; anim.db=2; return anim
@shot('4b',4.2,8.4)
def _():
    def m(n,t,u): n.x(browInnerUp=.75,eyeWide=.15+.3*ss(6.4,7,t),mouthFrown=.25); n.head(12-15*ss(6.0,6.7,t),0,10-6*u); n.gaze=(6,-16+18*ss(5.8,6.2,t))
    return nainacu([('4A1',4.6)],4.2,8.4,-1,8,.10,m,d=1.08)[2]
@shot('4c',8.4,11.4)
def _(): return kabircu(8.4,11.4,[],lambda k,t,u:(k.x(mouthSmile=.42,eyeWide=.12,browDown=.12),k.head(6,3+3*u,-8*ss(10.5,10.7,t)),setattr(k,'gaze',(-8*ss(10.45,10.6,t),3-12*ss(10.45,10.6,t)))))[2]
@shot('4d',11.4,13.8)
def _():
    h=house(100,lantern=(-1.52,1.62,.55)); h.E=16; p=phone(); p.rotation_euler=(0,0,rad(12)); p.location=(0,0,-5); bpy.context.view_layer.update(); hit=SC.ray_cast(bpy.context.view_layer.depsgraph,(-1.16,1.49,.60),(0,0,-1)); zt=hit[1].z+.0048; tm=texmat('top','old_planks_02',1.9,.40,.05,1.2,(1,.82,.66)); [setattr(q,'material',tm) for q in hit[4].material_slots]; print('table',hit[4].name if hit[4] else None,round(hit[1].z,4))
    area((-1.2,1.0,1.3),(-1.2,1.5,.5),2.2,.4,FIRE); area((-1.0,1.9,.85),(-1.15,1.5,.55),1.6,.3,MOON)
    def anim(t):
        z=(t-11.4)%1.2<.75; p.location=(-1.16+(.0016*sin(t*170) if z else 0),1.49+(.001*sin(t*143) if z else 0),zt); h.flick(t); u=(t-11.4)/2.4; cam((-1.10+.02*u,1.05+.04*u,1.02-.05*u),(-1.16,1.485,.545),62,3,shake=.004,t=t)
    anim.db=2; return anim
@shot('4e',13.8,21.2)
def _():
    h=house(100,lantern=(1.05,-.25,.75)); h.E=5; n,k=C('naina','kabir'); wet(k); n.place(.02,.10,0); k.place(.44,2.05,-10); hd=V((.02,.07,1.52)); key(hd,-1,8,11,1.1); area((.0,1.2,2.4),(.55,2.0,1.55),14,.5,FIRE); g=area(hd+V((.10,-.42,-.42)),hd,.9,.09,(.55,.80,1)); h.moon.data.energy=380
    def anim(t):
        u=(t-13.8)/7.4; v=ss(17.0,17.6,t); w=ss(18.7,20.6,t); n.x(browInnerUp=.55+.4*v,eyeWide=.12+.55*v,mouthSmile=.25*ss(15.4,15.9,t)*(1-ss(16.6,17.2,t)),jawOpen=.04+.10*v); n.head(9-9*v,0,-2+30*w); n.gaze=(2+20*ss(18.2,18.9,t),-14+14*ss(16.9,17.3,t)); n.p('spine03',0,0,10*w); k.blinks=False; k.x(mouthSmile=.45); k.head(8,8*ss(16.5,19,t),0); k.gaze=(-6,4); h.flick(t); cam(hd+V((.12,-1.10+.05*u,.03)),hd+V((.115,0,-.035)),50,3,shake=.007,t=t)
    anim.db=1; return anim
@shot('4f',21.2,25.6)
def _(): return kabircu(21.2,25.6,[('4Z2',21.9)],lambda k,t,u:(k.x(mouthSmile=.30,browDown=.35,eyeWide=.15),k.head(11,4,0),setattr(k,'gaze',(0,8))),d=1.06,zoom=.12,warm=5)[2]
@shot('4g',25.6,27.5)
def _():
    def m(n,t,u): n.x(browInnerUp=.95,eyeWide=.75,jawOpen=.14+.08*u,mouthStretch=.35); n.head(-5-2*u,0,10); n.gaze=(8,1); n.p('spine01',-3*u); n.blinks=False
    return nainacu([],25.6,27.5,-1,4,.06,m,d=.98,zoom=-.08)[2]
@shot('4h',27.5,30)
def _():
    h,k,an=kabircu(27.5,30,[],lambda k,t,u:(k.x(mouthSmile=.35+.6*ss(28.5,29.5,t),browDown=.45,eyeWide=.1+.5*ss(28.4,28.7,t),jawOpen=.10*ss(28.9,29.8,t)),k.head(14-5*u,8*ss(28.6,29.6,t),0),setattr(k,'gaze',(0,10))),cx=0,d=.80,zoom=.16,lens=72,warm=4); f=white_eyes(k)
    def anim(t): an(t); f(ss(28.35,28.65,t))
    return anim
# ---------------- PART 5: Amma's secret
@shot('5a',0,5.0)
def _():
    def m(n,t,u): n.x(browInnerUp=.7,browDown=.25,eyeWide=.4,mouthStretch=.15); n.head(-2,0,-14+4*sin(t*2.3)); n.gaze=(-10,-2); n.p('spine01',4*ss(.3,1.2,t))
    return nainacu([('5A1',.45)],0,5.0,-1,-12,-.12,m,d=1.2,zoom=.12,lens=62)[2]
@shot('5b',5.0,11.6)
def _(): return ammacu('5B1',5.5,5.0,11.6,1,6,.08,lambda a,t,u:(a.x(eyeSquint=.1,mouthSmile=.18*ss(9.5,11,t)),a.head(4,0,10-10*ss(6.2,7.2,t)),setattr(a,'gaze',(4-4*ss(6,6.5,t),0))),d=1.24,lens=66)[2]
@shot('5c',11.6,14.6)
def _():
    h=house(lantern=(-.62,1.62,.55)); photo(); h.E=9; s=area((-.75,.9,1.75),(-.28,2.18,1.6),7,.3,FIRE)
    def anim(t): u=(t-11.6)/3; h.flick(t); s.data.energy=7*(1+.18*nz(t,9,6)); cam((-.36+.05*u,.78+.42*u,1.58),(-.28,2.18,1.615),58,3,shake=.005,t=t)
    anim.db=2; return anim
@shot('5d',14.6,20.8)
def _(): return ammacu('5B2',14.8,14.6,20.8,1,-4,-.06,lambda a,t,u:(a.x(browInnerUp=.35*(1-ss(17,17.6,t)),mouthSmile=.30*ss(17.2,18.4,t),eyeWide=.2*ss(18,18.6,t)),a.head(5-3*ss(17,18,t),4*ss(17.4,18.6,t),-14+16*ss(16.6,17.4,t)),setattr(a,'gaze',(-8+8*ss(16.6,17,t),1))),d=1.10,lens=70)[2]
@shot('5e',20.8,24.0)
def _():
    def m(n,t,u): k=ss(22.6,23.2,t); n.x(browInnerUp=.95,eyeWide=.35+.4*k,mouthFrown=.2,jawOpen=.03+.12*k); n.head(-1,0,-8+20*k); n.gaze=(-5+14*k,0)
    return nainacu([('5A2',21.0)],20.8,24.0,-1,-4,.05,m,d=1.02,zoom=.16)[2]
@shot('5f',24.0,26.6)
def _():
    h=house(100); s=C('nishi'); wet(s,.6); s.place(.6,2.42,0); hd=V((.6,2.36,1.66)); key(hd,-1,5,26,1.6); h.E=12; h.moon.data.energy=420
    def anim(t):
        u=(t-24)/2.6; k=ss(24.7,26.0,t); s.blinks=False; s.base={**s.base,'jawOpen':0}; s.x(jawOpen=.05+.95*k,eyeWide=.4,browDown=.5*k); s.head(16-12*k,10*sin(t*9)*.25*k+6,0); s.gaze=(0,6); s.wind=.012; h.flick(t,1-.5*k); cam(hd+V((-.04,-1.40+.44*u,-.02)),hd+V((0,.02,-.04)),62,3,shake=.006+.02*k,t=t)
    return anim
@shot('5g',26.6,30)
def _():
    def m(n,t,u): k=ss(26.7,27.2,t); n.blinks=False; n.x(browInnerUp=.9,eyeWide=.8,jawOpen=.82*k,mouthStretch=.5*k,mouthFrown=.2*k,noseSneer=.3*k); n.head(-7*k,1.2*sin(t*21)*k,2+1.0*sin(t*17)*k); n.gaze=(0,2); [n.p('neck01',0,0,.8*sin(t*25)*k)]
    return nainacu([],26.6,30,-1,2,0,m,d=1.02,zoom=.32,lens=66)[2]
# ---------------- PART 6: the third call
def road(k_,lines,x=.1,y=.3):
    FOG.update(D=26); k=C('kabir'); [k.say(l,a) for l,a in lines]; k.place(x,y,0); return k
def roadcu(t0,t1,lines,mood,cx=.1,d=1.25,zoom=.16,lens=66,face=0):
    k=road('e',lines); k.place(.1,.3,face); hd=V((.1,.27,1.62)); area(hd+V((-.5,-1.0,-.55)),hd,8,.25,(1,.93,.82)); area(hd+V((.9,.75,.5)),hd,26,.35,MOON); area(hd+V((-.9,.5,.4)),hd,10,.4,MOON); area(hd+V((.9,-1.0,.1)),hd,2.0,.8,(.75,.85,1)); plateq('a',hd+V((cx,-d,.02)),hd+V((0,0,-.05)),lens,9,1.0,6)
    def anim(t): u=(t-t0)/(t1-t0); mood(k,t,u); cam(hd+V((cx,-d+zoom*u,.02)),hd+V((0,0,-.05)),lens,3,shake=.010,t=t)
    return k,anim
@shot('6a',0,4.4)
def _():
    k=road('e',[]); tr=torch(); hd=V((.1,.3,1.5)); area(hd+V((-.8,-1.4,-.2)),hd,14,.4,(1,.93,.82)); area(hd+V((1.0,.9,.7)),hd,40,.4,MOON); area(hd+V((-1.0,.9,.7)),hd,22,.4,MOON); bd=plateq('a',(.15,-2.25,1.50),(.08,.3,1.44),64,12,1.0,3); m0=bd.matrix_world.copy()
    def anim(t):
        w=2*pi*t*1.35; r=1-ss(3.5,4.2,t); k.place(.1+.02*sin(w)*r,.3,3*sin(w)*r,.035*abs(sin(w))*r)
        for s,x in(('L',1),('R',-1)):
            q=x*sin(w)*r; k.p('upperleg01.'+s,-30*q).p('lowerleg01.'+s,36*max(0,cos(w)*x)*r+6)
            if s=='L': k.p('upperarm01.L',26*q,0,-6).p('lowerarm01.L',-50*r-8,0,-42*r)
        k.p('upperarm01.R',-20,0,6).p('lowerarm01.R',-46+6*sin(w)*r,0,40); fist(k,'R',62); fist(k,'L',72); k.p('spine03',7*r,0,6*sin(w)*r); k.head(-4,0,22*sin(t*1.9)*r-20*(1-r)); k.gaze=(12*sin(t*2.4)*r-8*(1-r),0); k.x(browInnerUp=.55,eyeWide=.2,jawOpen=.10+.07*sin(t*7)); z=1+.05*t; bd.matrix_world=Matrix.Translation((0,1.5*t*.35,0))@m0; u=t/4.4
        cam((.15+.012*sin(w)*r,-2.25+.25*u,1.50+.015*sin(2*w)*r),(.08,.3,1.44),64,3,shake=.03,t=t)
    def post(t): tr((k.bone('finger3-1.R',False)+k.bone('finger3-2.R'))/2+V((0,.005,0)),(.35*sin(t*1.9),-1,-.35))
    anim.post=post; anim.wide=True; return anim
@shot('6b',4.4,8.0)
def _(): return roadcu(4.4,8.0,[],lambda k,t,u:(k.x(browInnerUp=.4+.4*ss(5.2,5.6,t),eyeWide=.1+.35*ss(5.0,5.3,t),jawOpen=.09+.04*sin(t*6)),k.head(0,-4*ss(5,5.6,t),-24+38*ss(5.2,6.0,t)),setattr(k,'gaze',(-10+22*ss(5.0,5.4,t),1)),k.p('spine02',-2*sin(t*6))),cx=-.12)[1]
@shot('6c',8.0,13.0)
def _():
    h=house(lantern=(-1.45,1.05,1.0),props=False); h.E=36; n=C('naina'); n.place(-1.05,1.86,180); box('fw',(0,-3.4,1.35),(4.9,.1,2.7),bpy.data.materials['wall2'],0); area((-.2,-1.2,2.3),(-1.2,-3.3,1.2),26,1,FIRE); h.moon.data.energy=520; h.moon.location=(-3.4,8,4.2); h.moon.rotation_euler=(V((-1.05,2.2,1.4))-h.moon.location).to_track_quat('-Z','Y').to_euler(); area((-1.7,3.6,1.7),(-1.05,1.9,1.5),7,.35,MOON); area((-.35,1.55,1.75),(-1.0,1.8,1.5),4,.25,FIRE)
    def anim(t):
        n.x(browInnerUp=1,eyeWide=.6,jawOpen=.28+.40*abs(sin(t*2.3)),mouthStretch=.35,mouthFrown=.3); n.head(-3+3*sin(t*5),0,7*sin(t*1.7)); q=max(0,sin(t*9)); p=max(0,-sin(t*9))
        for s,x,b in(('R',-1,q),('L',1,p)): n.p('upperarm01.'+s,-30-10*b,0,-4*x).p('lowerarm01.'+s,-88+14*b,0,-46*x); fist(n,s,46)
        h.flick(t); u=(t-8)/5; cam((-1.20+.12*u,4.6-.85*u,1.50),(-1.05,2.0,1.44),58,3,shake=.012+.01*q,t=t)
    anim.db=2; anim.wide=False; return anim
@shot('6d',13.0,17.4)
def _():
    return roadcu(13.0,17.4,[('6K1',15.3)],lambda k,t,u:(k.x(browInnerUp=.7,eyeWide=.25,mouthSmile=.35*ss(14.6,15.3,t)),k.head(-2,0,14-10*ss(13.6,14.4,t)),setattr(k,'gaze',(12-10*ss(13.5,14,t),1)),k.p('spine01',5*ss(16.2,17.2,t))),cx=.10,d=1.15)[1]
@shot('6e',17.4,19.4)
def _():
    def m(n,t,u): n.x(browInnerUp=1,eyeWide=.5,jawOpen=.45*abs(sin(t*4)),mouthFrown=.6,mouthStretch=.2,eyeSquint=.2); n.head(2,0,13*sin(t*7.5)); n.gaze=(0,0)
    return nainacu([],17.4,19.4,-1,0,.0,m,d=1.0,zoom=.12)[2]
@shot('6f',19.4,22.0)
def _():
    FOG.update(D=9); mesh('road',[(-6,-6,0),(6,-6,0),(6,14,0),(-6,14,0)],[(0,1,2,3)],texmat('rd','worn_asphalt',.8,.8,-.25,1.6)); tr=torch(); plateq('a',(0,-1.15,.17),(.02,.25,.60),42,13,1.0,5,1.2); area((1,2.4,2.2),(0,.3,0),24,.8,MOON); lf=area((0,-.4,.8),(0,.2,0),1.5,.5,(1,.93,.82))
    def anim(t):
        a=19.75; g=max(0,a-t); hit=max(0,t-a); z=.030+4.9*g*g*1.0+(.05*abs(sin(hit*13))*exp(-hit*7) if hit else 0); rl=rad(100*exp(-hit*2.2)*(1 if hit else 1)+0); d=(cos(rad(205)+rl),sin(rad(205)+rl)*.9,-.02-1.2*g); on=1 if t<20.75 else (0 if (t<20.85 or 20.95<t<21.05 or t>21.2) else .8); tr((.06+.05*min(1,hit),.05,z),d,on,.10); lf.data.energy=1.5*on; cam((.0,-1.15,.17),(.02,.25,.07),42,3,shake=.006,t=t)
    anim.exp=.9; return anim
@shot('6g',22.0,28.4)
def _():
    h=house(lantern=(-.64,.34,1.22)); a=C('amma'); a.place(-.25,.5,-10); hd=V((-.25,.46,1.42)); L=key(hd,-1,9,12,.9); h.E=8; e0=[o.data.energy for o in L]; box('wire',(-.64,.34,2.05),(.004,.004,1.02),mat('wr',(.03,.03,.03),.5,1),0)
    def anim(t):
        u=(t-22)/6.4; b=ss(26.9,27.25,t); k=1-ss(27.25,27.7,t); a.x(mouthSmile=.22*ss(24,26,t),eyeWide=.15*ss(24.4,25,t)); a.x(**{'viseme_U':.9*b*k,'cheekPuff':.4*b*k} if False else {'viseme_U':.9*b*k}); a.head(5+3*b,0,-18+18*ss(24.0,24.8,t)-22*ss(26.4,26.9,t)); a.gaze=(-10+10*ss(23.8,24.2,t)-10*ss(26.3,26.7,t),-3*b); o=1-ss(27.2,27.45,t)
        for q,e in zip(L,e0): q.data.energy=e*(max(o,.03) if q is not L[1] else .25+.75*o)
        h.flick(t,max(o,.002)); s=max(.001,.40*o); h.halo.scale=(s,s,s); cam(hd+V((-.17,-1.42+.10*u,-.02)),hd+V((-.16,0,-.07)),50,3,shake=.007,t=t)
    return anim
