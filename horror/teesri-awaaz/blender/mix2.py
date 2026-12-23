import numpy as np,json,re,subprocess,sys
from aud import rd,env,trim,pitch,verb,SR
from scipy.signal import butter,sosfilt
from scipy.ndimage import gaussian_filter1d
O='../film/raw/'
LINES={1:dict(N1=.25,A1=8.0,K1=11.7,C1=17.9,A2=21.7,B1=24.2),2:dict(B1=3.85,B2=8.35,A1=15.75,B3=21.5,C1=27.45),3:dict(A1=1.5,C1=4.3,A2=7.8,C2=15.8,A3=18.45),4:dict(Z1=.5,A1=4.6,K1=14.6,Z2=21.9),5:dict(A1=.45,B1=5.5,B2=14.8,A2=21.0),6:dict(C1=2.4,C2=13.2,K1=15.3,N1=21.7,Y1=28.55)}
W=json.load(open('words.json'))
CUTS={1:[7.9,11.5,15,17.6,21.6,24.1,28.7]}
for k,a,b,_ in json.load(open('shots.json')): CUTS.setdefault(int(k[0]),[]).append(b)
def pk(x,p): return x*p/np.abs(x).max()
def tr(x): e=env(x);i=np.where(e>e.max()*.05)[0]; return x[max(0,i[0]*480-240):(i[-1]+20)*480]
MUS=rd(O+'eVuB4S9YKbXlsygbqzlA.mp3');STING=pk(tr(rd(O+'583bdrE53oNqNEx9Ombx.mp3')),.75);RISE=pk(tr(rd(O+'FTUN4FGCDzMNTg13yYrm.mp3')),.4);STEP=pk(tr(rd(O+'TnLumX6v6ANUUZM7KAHI.mp3'))[:int(.35*SR)],.2)
AMB=pk(rd('raw/forest.mp3'),.30);SHR=pk(tr(rd('raw/shriek.mp3')),.75)
rng=np.random.default_rng(3); t=np.arange(int(1.6*SR))/SR; BOOM=np.sin(2*np.pi*(48*t+18*(1-np.exp(-t*9))))*np.exp(-t*3.2)*.7
hb=np.arange(int(.22*SR))/SR; HB=np.sin(2*np.pi*(52*hb))*np.exp(-hb*16)*.5
q=np.arange(int(.16*SR))/SR; GR=pk(sosfilt(butter(2,[500,3800],'band',fs=SR,output='sos'),rng.standard_normal(len(q)))*np.exp(-q*28)*(1+.6*np.sin(2*np.pi*70*q)),.17)
q=np.arange(int(.03*SR))/SR; REL=pk(np.sin(2*np.pi*1500*q)*np.exp(-q*220),.05)
def beats(a,b,per=.85):
    o=[];x=a
    while x<b: o+=[(x,HB,1),(x+.24,HB,.7)]; x+=per
    return o
FX={1:[(i*.5+.0,REL,1) for i in range(0,30)]+[(15.1+i*.543,GR,1-.13*i) for i in range(5)]+[(0,BOOM,.8),(17.75,BOOM,.6),(19.95,BOOM,.5),(26.2,RISE,.9),(28.72,STING,1),(28.74,SHR,1),(28.74,BOOM,1)]+beats(20.4,24.0)+beats(24.8,28.3,.7)}
KN=pk(tr(rd('raw/knock.mp3')),.75); CR=pk(tr(rd('raw/creak.mp3')),.5); RI=pk(tr(rd('raw/ring.mp3')),.35)
def hum(n,f=41,g=.16): x=np.arange(int(n*SR))/SR; return g*np.sin(2*np.pi*f*x)*(1+.5*np.sin(2*np.pi*.7*x))*np.minimum(1,np.minimum(x/1.2,(n-x)/.3))
def thud(f,g): x=np.arange(int(.25*SR))/SR; return g*np.sin(2*np.pi*f*x)*np.exp(-x*22)
def kn(g=.8): return pk(KNK(),g)
def KNK():
    x=np.arange(int(.5*SR))/SR; n=rng.standard_normal(len(x)); n=sosfilt(butter(2,[180,1400],'band',fs=SR,output='sos'),n)*np.exp(-x*45)*2.2; y=n+np.sin(2*np.pi*96*x)*np.exp(-x*24)*1.1; return verb(y.astype(np.float32),.9,.18)
def blow():
    x=np.arange(int(.55*SR))/SR; return pk(sosfilt(butter(2,[400,3000],'band',fs=SR,output='sos'),rng.standard_normal(len(x)))*np.sin(np.pi*x/.55)**1.5,.25)
def clatter():
    y=np.zeros(int(1.2*SR))
    for a,g in((0,1),(.24,.5),(.40,.3),(.50,.18)):
        x=np.arange(int(.12*SR))/SR; z=(np.sin(2*np.pi*2100*x)+.6*np.sin(2*np.pi*3370*x)+.8*np.sin(2*np.pi*240*x))*np.exp(-x*45)*g; i=int(a*SR); y[i:i+len(z)]+=z
    return pk(y,.4)
def heart(a,b,per=.85): return beats(a,b,per)
steps=[(i*.37+.02,GR,.9) for i in range(10)]
FX.update({
 2:[(0,BOOM,.6),(.95,thud(120,.6),1),(1.18,thud(160,.45),1),(19.9,BOOM,.6),(20.4,RISE,.7),(25.45,kn(),1),(26.15,kn(),1),(26.85,kn(),1),(27.75,BOOM,.8)]+heart(20.6,25),
 3:[(0,BOOM,.6),(4.0,hum(3.6),1),(14.2,hum(4),1.0),(22.75,thud(140,.6),1),(23.0,CR,1),(26.2,BOOM,.9),(28.2,STING,.9),(28.2,BOOM,.9)]+heart(11.2,15.6,.95)+heart(24.6,28,.7),
 4:[(0,BOOM,.6),(8.4,hum(2),1),(10.4,RI[:int(3.35*SR)],1.0),(17.0,BOOM,.7),(18.3,RISE,.7),(25.6,BOOM,.6),(28.4,STING,1),(28.4,BOOM,1),(28.6,hum(1.4,55,.3),1)]+heart(17.4,21.4,.75)+heart(25.7,28.3,.6),
 5:[(0,BOOM,.6),(11.6,STING,.45),(11.6,BOOM,.7),(20.2,hum(3.8),1),(24.0,BOOM,1),(24.2,RISE,1.0),(24.75,SHR,.9),(26.62,BOOM,1.1)]+heart(22.2,24),
 6:steps+[(0,BOOM,.6),(4.9,BOOM,.5),(8.0,hum(5,36,.22),1)]+[(8.1+i*.349,thud(70,.4),1) for i in range(14)]+[(17.4,hum(2,44,.2),1),(19.75,clatter(),1),(20.75,REL,2),(21.2,REL,2),(21.25,BOOM,1),(26.95,blow(),1),(27.4,BOOM,.9)]})
# ambience level over time (outside loud, inside low)
AM={1:([0,17.6,17.8,20.9,21.2,28.7,28.75],[1,1,.25,.25,.7,.7,.2]),2:([0,30],[.30,.30]),3:([0,14.2,14.4,18,23,24,28.2,28.3],[.3,.3,.05,.1,.3,.8,.8,.2]),4:([0,21,21.3,30],[.7,.6,.15,.1]),5:([0,24,24.2,26.6,26.65],[.3,.3,.7,.7,0]),6:([0,4.4,5,7.9,8.0,12.9,13,21.2,21.3,28.3,28.4],[1,1,.4,.4,.08,.08,.8,.8,.3,.3,0])}
MG={5:([0,26.55,26.6],[1,1,0]),6:([0,27.4,28.3],[1,1,0]),3:([0,14.2,14.6,17.8,18.4],[1,1,.3,.3,1])} # music level
MO={1:0,2:20,3:40,4:12,5:55,6:30}; DIG='०१२३४५६'
def ass(p):
    f=lambda x:'%d:%02d:%05.2f'%(x//3600,x//60%60,x%60); col={'N':'&H00FFFFFF','A':'&H00B8D0FF','K':'&H00F0D8A8','B':'&H0070D8FF','C':'&H006868FF','Z':'&H003030FF','Y':'&H006868FF'}
    h="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
    h+="Style: C,BalooX,88,&H00FFFFFF,&H0,&H00100808,&H80000000,0,0,0,0,100,100,0,0,1,5,3,2,90,90,400,1\nStyle: T,BalooX,165,&H00E8E8F0,&H0,&H00080408,&H80000000,0,0,0,0,100,100,0,0,1,4,6,8,60,60,250,1\nStyle: P,BalooX,66,&H003838E0,&H0,&H00080408,&H80000000,0,0,0,0,100,100,0,0,1,4,3,8,60,60,465,1\nStyle: E,BalooX,84,&H00FFFFFF,&H0,&H00101080,&H80000000,0,0,0,0,100,100,0,0,1,7,3,8,60,60,250,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    ev=[(0.1,3.6,'T','{\\fad(400,400)}तीसरी आवाज़'),(0.5,3.6,'P','{\\fad(400,400)}भाग %s / ६'%DIG[p]),*([(29.0,29.98,'E','{\\fad(120,0)}आगे... भाग %s में'%DIG[p+1])] if p<6 else [])]
    for l,s in LINES[p].items():
        ch=[[]]
        for w in W[f'{p}{l}']:
            if ch[-1] and (len(' '.join(x[0] for x in ch[-1])+w[0])>(23 if re.search(r'[।!?,]$',w[0]) and len(w[0])<7 else 17) or re.search(r'[।!?]$|\.\.\.$',ch[-1][-1][0]) and len(' '.join(x[0] for x in ch[-1]))>3): ch.append([])
            ch[-1].append(w)
        for i,c in enumerate(ch):
            a=s+c[0][1]-.05; b=s+(min(ch[i+1][0][1]-.05,c[-1][2]+.5) if i+1<len(ch) else c[-1][2]+.25); ev.append((a,b,'C','{\\c%s&\\fad(60,60)}%s'%(col[l[0]],' '.join(x[0] for x in c))))
    cs=sorted(e for e in ev if e[2]=='C'); st=[e[0] for e in cs]
    ev=[e for e in ev if e[2]!='C']+[(a,min([b]+[q for q in st if q>a]+[q for q in CUTS[p] if q>a+.3]),k,x) for a,b,k,x in cs]
    open(f'cap{p}.ass','w').write(h+''.join(f'Dialogue: 0,{f(a)},{f(b)},{s},,0,0,0,,{x}\n' for a,b,s,x in ev))
for p in map(int,sys.argv[1:]):
    N=30*SR; vo=np.zeros(N);fx=np.zeros(N)
    def put(B,x,at,g=1): i=int(at*SR); x=x[:N-i]; B[i:i+len(x)]+=x*g
    for l,s in LINES[p].items(): put(vo,np.fromfile(f'vox/{p}{l}.f32',np.float32),s,1.1 if l[0] in 'NC' else 1.0*(.8 if l=='Y1' else 1))
    for a,x,g in FX[p]: put(fx,x,a,g*.8)
    o=int(MO[p]*SR); mu=pk(np.resize(MUS[o:],N),.26); am=np.resize(AMB,N)*np.interp(np.arange(N)/SR,*AM[p]); mu=mu*np.interp(np.arange(N)/SR,*MG.get(p,([0,30],[1,1])))
    e=np.repeat(env(vo),480); e=np.pad(e,(0,max(0,N-len(e))))[:N]; dk=gaussian_filter1d((e[240::480]>.012).astype(float),9); duck=1-.5*np.clip(np.interp(np.arange(N),np.arange(len(dk))*480+240,dk),0,1); bed=(mu+am)*duck+fx
    dl=int(.011*SR); S=np.stack([vo+bed,vo+np.concatenate([np.zeros(dl),bed[:-dl]])*.95],1)*np.interp(np.arange(N)/SR,[0,.05,29.75,30],[0,1,1,0])[:,None]
    subprocess.run(['ffmpeg','-v','0','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000',f'mix{p}.wav'],input=np.tanh(S).astype(np.float32).tobytes()); ass(p)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f'mix{p}.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1]; er=np.sqrt((vo[e>.012]**2).mean())/np.sqrt((bed[e>.012]**2).mean()); print(p,re.findall(r'(?:I:|Peak:)\s+\S+',r),'voice/bed dB',round(20*np.log10(er),1))
