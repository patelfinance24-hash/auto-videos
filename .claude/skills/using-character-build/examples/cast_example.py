# Three example people. Copy the pattern, not the faces: design new ones for every project.
from human import *

def raghu():  # night watchman, about 65
    h=human('raghu',dict(gender=1,age=.84,muscle=.42,weight=.52,proportions=.5,height=.5),(.34,.46,.20),'onlytheghosts_old_eurasian_male',
      [('head/head-square',.35),('nose/nose-hump-incr',.5),('nose/nose-width2-incr',.4),('nose/nose-point-down',.25),('eyes/*eye-bag-incr',.5),('eyes/*eye-epicanthus-out',.6),('mouth/mouth-laugh-lines-in',.5),('cheek/*cheek-volume-decr',.3),('ears/*ear-scale-incr',.4),('chin/chin-width-incr',.3)],
      brow='mindfront_eyebrows_05',skin_kw=dict(val=.52,sat=1.12,tint=(1,.86,.70),rough=.54,wrinkle=.7,pore=.2))
    arms_down(h,38); recolor(h,'Eyebrows',(.16,.15,.14))
    clothes(h,'suit','male_casualsuit01',val=.8,sat=.5,tint=(1,.90,.72)); clothes(h,'shoes','shoes04',val=.5,rough=.5,weave=0,bump=0)
    grey=hair_mat('grey',rough=.36,col=(.23,.22,.21))
    def st(p,s,r,sd): # short, combed back and to the side
        top=max(0,min(1,r.z/.05)); return V((.45+.3*sd,.55-.3*sd,.15*top-9*s-1.3*(1-top)))+r.normalized()*(.35*top+.08)
    grow(h,[h.b],st,n=13000,L=.036,step=.0055,layer=.007,clump=500,cl=.45,jitter=.3,lenvar=.4,r0=.00012,mat=grey,lens=lambda p:.28+.72*max(0,min(1,(p.z-.012)/.035)))
    scalp_tint(h,(.10,.095,.09),.7); beard(h,grey,n=8000,L=.006); keys(h,browDown=.15,eyeSquint=.12); return h

def tara():  # student, about 28
    sk='onlytheghosts_young_eurasian_female'; kw=dict(val=.66,sat=1.12,tint=(1,.84,.68),rough=.46,wrinkle=.15)
    h=human('tara',dict(gender=0,age=.53,muscle=.45,weight=.5,proportions=.7,height=.52),(.34,.46,.20),sk,
      [('head/head-round',.4),('nose/nose-scale-vert-decr',.2),('nose/nose-width2-incr',.2),('nose/nose-point-up',.2),('eyes/*eye-scale-incr',.45),('eyes/*eye-epicanthus-out',.6),('mouth/mouth-lowerlip-volume-incr',.4),('mouth/mouth-scale-horiz-incr',.2),('chin/chin-height-decr',.3),('cheek/*cheek-volume-incr',.25)],
      brow='mindfront_eyebrows_10',skin_kw=kw)
    arms_down(h,38); recolor(h,'Eyebrows',(.008,.005,.004)); recolor(h,'Eyelashes',(.003,.002,.002))
    clothes(h,'pants','toigo_wool_pants',val=.5); sw=clothes(h,'sweater','toigo_fisherman_sweater',tint=(.75,.42,.12),val=.9,over='pants'); clothes(h,'shoes','shoes04',val=.5,rough=.5,weave=0,bump=0)
    def st(p,s,r,sd): # centre parting, falls behind the shoulders
        side=1 if r.x>=0 else -1
        if s<.15 and p.y<.055: return V((side*max(0,.7-s*7),.95,-.18-s*4.5))
        return V((-p.x*2,(.085-p.y)*6,-1))
    grow(h,[h.b,sw],st,n=16000,L=.42,layer=.013,clump=280,cl=.55,mat=hair_mat('dark',.97,.15,.28)); scalp_tint(h,(.012,.008,.007),.7)
    jhumka(h,jewel_mat('silver',(.75,.75,.78),1,.25)); keys(h,browInnerUp=.1,mouthSmile=.12); return h

def kamla():  # neighbour, about 48, in a draped saree (cloth simulation, takes a little longer)
    h=human('kamla',dict(gender=0,age=.70,muscle=.4,weight=.62,proportions=.5,height=.42),(.34,.46,.20),'onlytheghosts_middle_aged_eurasian_female',
      [('head/head-round',.6),('nose/nose-width2-incr',.45),('nose/nose-hump-incr',.2),('eyes/*eye-bag-incr',.3),('eyes/*eye-epicanthus-out',.6),('mouth/mouth-laugh-lines-in',.35),('cheek/*cheek-volume-incr',.35),('chin/chin-width-incr',.3)],
      brow='mindfront_eyebrows_08',skin_kw=dict(val=.56,sat=1.15,tint=(1,.85,.68),rough=.5,wrinkle=.45,pore=.16))
    arms_down(h,38); recolor(h,'Eyebrows',(.012,.008,.006)); blouse,lower,pallu=saree(h,(.05,.16,.15),(.22,.015,.03),skin_waist=(-.485,-.44))
    def st(p,s,r,sd): # centre parting, combed tight to the back
        side=1 if r.x>=0 else -1; return V((side*max(0,.35-s*3),1,-.25-s*2)) if p.y<.09 else V((-p.x*3,-.3,-1))
    grow(h,[h.b,blouse],st,n=15000,L=.20,layer=.008,clump=220,cl=.35,jitter=.4,mat=hair_mat('salt',.80,.15,.34)); scalp_tint(h,(.03,.025,.022),.7)
    gold=jewel_mat('gold'); jhumka(h,gold); bangles(h,[jewel_mat('red',(.35,.01,.01),.2,.3),gold]); bindi(h,jewel_mat('bindi',(.32,.004,.004),0,.6)); keys(h,browInnerUp=.1); return h
