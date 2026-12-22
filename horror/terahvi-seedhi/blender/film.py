import sys,os,json,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sets import *
HERE=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(HERE+'/vox/d.json')); FPS=12
P={};PR={};cam=None;scn=None;T=0;PART=1
SPK=dict(A='aarav',M='meera',Q='maa',F='fake',S='shade',G='ghost')
LINES={1:dict(N1=.4,M1=5.8,A1=11.2,A2=17.2,A3=21.3,M2=23.0,S1=25.8),
2:dict(N1=.4,F1=6.1,A1=10.6,M1=12.9,F2=16.8,Q1=23.0),
3:dict(Q1=.6,M1=6.0,A1=11.9,Q2=17.3,N1=23.5),
4:dict(N1=.4,F1=5.1,M1=7.6,Q1=10.6,F2=13.9,S1=17.8,M2=23.3,A1=25.5),
5:dict(N1=.4,Q1=4.9,G1=10.0,A1=14.1,S1=17.0,A2=24.0),
6:dict(N1=.3,A1=4.9,S1=7.7,A2=10.1,N2=16.6,A3=19.9,M1=22.9,N3=26.2)}
FAKEQ={2:'fake',3:None}
def speaker(part,l):
    if part==2 and l=='Q1' or part==3 and l=='Q1': return 'fake'
    return SPK.get(l[0])
def K(t,ks):
    if t<=ks[0][0]: return ks[0][1]
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:
            u=sm((t-a)/(b-a)); 
            return lerp(x,y,u) if not isinstance(x,(tuple,list)) else tuple(lerp(i,j,u) for i,j in zip(x,y))
    return ks[-1][1]
def voice(who,t):
    for l,s in LINES[PART].items():
        d=D[f'{PART}{l}']; 
        if speaker(PART,l)==who and s<=t<s+d['dur']:
            e=d['env']; i=int((t-s)*FPS+.01); return (e[i] if i<len(e) else 0),t-s
    return 0,None
def hand(who,x,o,f,u):
    k=P[who].K; L=sum(k['al']); return (x*k['shw']+x*o*L,-f*L,k['sh']-k['hip']+u*L)
SEED=dict(aarav=1.3,meera=4.1,maa=2.2,fake=7.7,shade=9.1,ghost=5.5)
def act(who,t,pos,yaw=0,L=None,R=None,fear=0,talk=1,**k):
    """pose with automatic lip-sync, blinking, breathing, head bob, talking hands, trembling."""
    p=P[who]; sd=SEED[who]; e,lt=voice(who,t); e=min(1,e)*talk
    if e>0 or lt is not None:
        k['mo']=max(k.get('mo',0),.05+.40*e if e>.08 else .02); k['mw']=k.get('mw',.26)*(1+.22*sin(t*17+sd))-.03*(e<.3)
        k['hp']=k.get('hp',0)+4*e*sin(t*5.5+sd)-2*e; k['hr']=k.get('hr',0)+3.0*sin(t*2.9+sd); k['hy']=k.get('hy',0)+4*sin(t*2.1+sd*2); k['brow']=k.get('brow',0)+.35*e
        w=.10*sin(t*5+sd); v=.12*e*abs(sin(t*4.2+sd))
    else: w=0;v=0
    bl=(t*1.0+sd)%3.1
    if 'blink' not in k and not k.get('white') : k['blink']=1.0 if bl<.09 else (.5 if bl<.18 else 0)
    k['bob']=k.get('bob',0)+.006*sin(t*2.6+sd); k['hr']=k.get('hr',0)+1.2*sin(t*1.1+sd); k['side']=k.get('side',0)+1.0*sin(t*.9+sd)
    if fear:
        r=random.Random(int(t*FPS)*7+int(sd*10)); j=fear*.006; pos=(pos[0]+r.uniform(-j,j),pos[1]+r.uniform(-j,j),pos[2]); k['hr']+=r.uniform(-1.6,1.6)*fear; k['brow']=k.get('brow',0)+fear*.9; k['open']=k.get('open',1)*(1+.18*fear)
        if lt is None and 'mo' not in k: k['mo']=.05*fear+.02*r.random(); k['mw']=.2; k['smile']=-.35
    if L: k['hl']=hand(who,-1,L[0]+w*.4,L[1]+v*.5,L[2]+v)
    if R: k['hr_']=hand(who,1,R[0]-w*.4,R[1]+v*.5,R[2]+v)
    p.hide(False); p.pose(pos=pos,yaw=yaw,**k); p.used=True
HZ=dict(aarav=1.2,meera=1.01,maa=1.53,fake=1.53,shade=2.38,ghost=1.01)
def shot(fr,to,lens=35,shake=0,roll=0):
    r=random.Random(int(T*FPS)); q=lambda:r.uniform(-1,1)*shake
    d=.006; h=(d*sin(T*1.3),d*sin(T*1.7+1),d*sin(T*1.1+2))
    look(cam,(fr[0]+q()+h[0],fr[1]+q()+h[1],fr[2]+q()+h[2]),(to[0]+q()+h[1],to[1],to[2]+q()),lens,roll+r.uniform(-1,1)*shake*30)
def cu(who,pos,yaw,ang=0,dist=1.7,dh=0,lens=50,drop=.10,side=0,key=26,col=(1,.78,.55),shake=0,roll=0,ka=35):
    """close-up around a puppet's head, with a matching soft key light"""
    a=rad(yaw+ang); z=pos[2]+HZ[who]*1.0; c=(pos[0]+sin(a)*dist+cos(a)*side,pos[1]-cos(a)*dist+sin(a)*side,z+dh)
    shot(c,(pos[0]+cos(a)*side,pos[1]+sin(a)*side,z-drop),lens,shake,roll)
    b=rad(yaw+ang+ka); keyl((pos[0]+sin(b)*1.5,pos[1]-cos(b)*1.5,z+.75),(pos[0],pos[1],z),key,col)
def keyl(loc,to,e,col=(1,.78,.55)):
    o=PR['key']; o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); o.data.energy=e; o.data.color=col; o.hide_render=e<=0
def att(name,par,loc,rot=(0,0,0),sc=1):
    o=PR[name]; o.parent=par; o.location=loc; o.rotation_euler=tuple(rad(a) for a in rot); o.scale=(sc,)*3; PR['on'].add(name)
def climb(s):
    """feet and body for stair progress s (in steps); returns pos-y, pos-z, feet(world offsets y,z)"""
    k=math.floor(s); f=s-k; g=sm(f); st=lambda i:((i-.5)*RUN,min(i,14)*RISE if i>0 else 0)
    y=(s-.5)*RUN-.05; z=max(0,(s-.30*(1 if s>=1 else s)))*RISE+.0
    a=st(k); p0,p1=st(k-1),st(k+1); mv=(lerp(p0[0],p1[0],g),lerp(p0[1],p1[1],sm(min(1,f*1.6)))+.07*sin(pi*f)*(f>0))
    F=[mv,a] if k%2 else [a,mv]; return y,z,F
def stairs(who,t,s,x=0,up=True,**k):
    y,z,F=climb(s); yw=180 if up else 0; q=-1 if up else 1; sw=P[who].shw*.62
    feet=[(-sw,q*(F[0][0]-y),F[0][1]-z),(sw,q*(F[1][0]-y),F[1][1]-z)]
    if up: feet=[(-sw,-(F[0][0]-y),F[0][1]-z),(sw,-(F[1][0]-y),F[1][1]-z)]
    pos=(x,y,z); act(who,t,pos,yw+k.pop('dy',0),feet=feet,**k); return pos
def B(x,y,z=0): return (20+x,y,z)
def E(x,y,z=0): return (200+x,y,z)
def door(a): G['door'].rotation_euler=(0,0,rad(-a))
def flick(t,s=1): r=random.Random(int(t*FPS)+int(s*99)); return r.choice((.15,.4,1,1,.9))
def glow(v,v14=0): emis(G['g13'],v*.5); emis(G['g14'],v14*.45)
WARM=(1,.78,.55);COOL=(.55,.72,1);RED=(1,.18,.1)
exec(open(HERE+'/shots.py').read())
def frame(part,f):
    global T,PART; PART=part; T=t=f/FPS
    for a,b,st,fn in SHOTS[part]:
        if a<=t+1e-6<b: break
    for p in P.values(): p.used=False
    PR['on']=set(); [setattr(PR[n],'parent',None) for n in('note1','note2','doll')]; keyl((0,0,5),(0,0,0),0)
    if 'g13' in G: glow(0)
    if 'port' in G: 
        for o,p,ph in G['dust']: o.location=(p[0]+.12*sin(t*.4+ph),p[1]+.1*sin(t*.3+ph*2),p[2]+.15*sin(t*.23+ph))
    if 'door' in G: door(0)
    if 'fog' in G:
        for o,x in G['fog']: o.location.x=x+.25*t
    PR['burst'].location=(0,0,-60)
    lights(st); fn(t,(t-a)/(b-a))
    if 'port' in G:
        for o,p,ph in G['dust']: o.hide_render=(o.location-cam.location).length<2.4
    for p in P.values():
        if not p.used and not p.hidden: p.hide(True)
    for n in('note1','note2','doll'):
        if n not in PR['on']: PR[n].parent=None; PR[n].location=(0,0,-60)
def init(sets,w=540,h=960,spp=6,threads=1):
    global scn,cam; G.clear(); scn,cam=setup(w,h,spp,threads); build(sets)
    for n,k in dict(aarav='boy',meera='girl',maa='maa',fake='maa',shade='shade',ghost='girl').items(): P[n]=Puppet(n,k); P[n].used=False
    for n in('note1','note2'): PR[n]=empty(n); note(HERE+f'/{n}.png',PR[n])
    PR['doll']=doll(); PR['key']=area((0,0,5),(0,0,0),1,WARM,.7)
    X=PR['burst']=empty('burst'); r=random.Random(6); m=mat('shard','#060609',.4); em=mat('ember','#FF3208',.5,emit=2.2); PR['bits']=[]
    for i in range(110):
        v=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*r.uniform(.5,2.6); o=ball(r.uniform(.012,.06),(0,0,0),X,m if i%3 else em,(1,r.uniform(.15,.5),r.uniform(.8,2.6)),(r.random()*6,r.random()*6,0),seg=4); PR['bits'].append((o,v,r.random()))
def burst(pos,u):
    PR['burst'].location=pos
    for o,v,q in PR['bits']: k=1-(1-min(1,u))**2.2; o.location=(v.x*k,v.y*k,v.z*k-.9*u*u+.35*q); s=max(.01,1-u*.9); o.scale=(s,s*.4,s*1.8)
def setfor(part,f):
    for a,b,st,fn in SHOTS[part]:
        if a<=f/FPS+1e-6<b: return st
if __name__=='__main__':
    # film.py outdir w h spp threads frames...   frames: part:f0-f1[:step]  (keeps existing files)
    out,w,h,spp,th=sys.argv[1],*map(int,sys.argv[2:6]); todo=[]
    for a in sys.argv[6:]:
        q=a.split(':'); r=q[1].split('-'); todo+=[(int(q[0]),f) for f in range(int(r[0]),int(r[-1])+1,int(q[2]) if len(q)>2 else 1)]
    os.makedirs(out,exist_ok=True)
    for st in('hall','bedroom','exterior'):
        L=[(p,f) for p,f in todo if setfor(p,f)==st and not os.path.exists(f'{out}/p{p}_{f:04d}.png')]
        if not L: continue
        init((st,),w,h,spp,th)
        for p,f in L:
            fn=f'{out}/p{p}_{f:04d}.png'
            if os.path.exists(fn) or os.path.exists(fn+'.lock'): continue
            open(fn+'.lock','w').close()
            try:
                t0=time.time(); frame(p,f); scn.render.filepath=fn[:-4]+'.tmp.png'; bpy.ops.render.render(write_still=True); os.rename(fn[:-4]+'.tmp.png',fn); print('OK',p,f,round(time.time()-t0,1),flush=True)
            except Exception as e:
                import traceback; print('ERR',p,f,traceback.format_exc(),flush=True)
            os.remove(fn+'.lock')
