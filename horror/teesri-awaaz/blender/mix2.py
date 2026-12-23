import numpy as np,json,re,subprocess,sys
from aud import rd,env,trim,pitch,verb,SR
from scipy.signal import butter,sosfilt
from scipy.ndimage import gaussian_filter1d
O='../film/raw/'
LINES={1:dict(N1=.25,A1=8.0,K1=11.7,C1=17.9,A2=21.7,B1=24.2)}
W=json.load(open('words.json'))
CUTS={1:[7.9,11.5,15,17.6,21.6,24.1,28.7]}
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
MO={1:0}; DIG='०१२३४५६'
def ass(p):
    f=lambda x:'%d:%02d:%05.2f'%(x//3600,x//60%60,x%60); col={'N':'&H00FFFFFF','A':'&H00B8D0FF','K':'&H00F0D8A8','B':'&H0070D8FF','C':'&H006868FF','Z':'&H003030FF'}
    h="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
    h+="Style: C,BalooX,88,&H00FFFFFF,&H0,&H00100808,&H80000000,0,0,0,0,100,100,0,0,1,5,3,2,90,90,400,1\nStyle: T,BalooX,165,&H00E8E8F0,&H0,&H00080408,&H80000000,0,0,0,0,100,100,0,0,1,4,6,8,60,60,250,1\nStyle: P,BalooX,66,&H003838E0,&H0,&H00080408,&H80000000,0,0,0,0,100,100,0,0,1,4,3,8,60,60,465,1\nStyle: E,BalooX,84,&H00FFFFFF,&H0,&H00101080,&H80000000,0,0,0,0,100,100,0,0,1,7,3,8,60,60,250,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    ev=[(0.1,3.6,'T','{\\fad(400,400)}तीसरी आवाज़'),(0.5,3.6,'P','{\\fad(400,400)}भाग %s / ६'%DIG[p]),(29.0,29.98,'E','{\\fad(120,0)}'+('आगे... भाग %s में'%DIG[p+1] if p<6 else 'समाप्त...?'))]
    for l,s in LINES[p].items():
        ch=[[]]
        for w in W[f'{p}{l}']:
            if ch[-1] and (len(' '.join(x[0] for x in ch[-1])+w[0])>17 or re.search(r'[।!?]$|\.\.\.$',ch[-1][-1][0]) and len(' '.join(x[0] for x in ch[-1]))>3): ch.append([])
            ch[-1].append(w)
        for i,c in enumerate(ch):
            a=s+c[0][1]-.05; b=s+(min(ch[i+1][0][1]-.05,c[-1][2]+.5) if i+1<len(ch) else c[-1][2]+.25); ev.append((a,b,'C','{\\c%s&\\fad(60,60)}%s'%(col[l[0]],' '.join(x[0] for x in c))))
    cs=sorted(e for e in ev if e[2]=='C'); st=[e[0] for e in cs]
    ev=[e for e in ev if e[2]!='C']+[(a,min([b]+[q for q in st if q>a]+[q for q in CUTS[p] if q>a+.3]),k,x) for a,b,k,x in cs]
    open(f'cap{p}.ass','w').write(h+''.join(f'Dialogue: 0,{f(a)},{f(b)},{s},,0,0,0,,{x}\n' for a,b,s,x in ev))
for p in map(int,sys.argv[1:]):
    N=30*SR; vo=np.zeros(N);fx=np.zeros(N)
    def put(B,x,at,g=1): i=int(at*SR); x=x[:N-i]; B[i:i+len(x)]+=x*g
    for l,s in LINES[p].items(): put(vo,np.fromfile(f'vox/{p}{l}.f32',np.float32),s,1.1 if l[0] in 'NC' else 1.0)
    for a,x,g in FX[p]: put(fx,x,a,g*.8)
    o=int(MO[p]*SR); mu=pk(np.resize(MUS[o:],N),.26); am=np.resize(AMB,N)*np.interp(np.arange(N)/SR,[0,17.6,17.8,20.9,21.2,28.7,28.75],[1,1,.25,.25,.7,.7,.2])
    e=np.repeat(env(vo),480); e=np.pad(e,(0,N-len(e))); duck=1-.5*np.clip(gaussian_filter1d((e>.012).astype(float),SR*.09),0,1); bed=(mu+am)*duck+fx
    dl=int(.011*SR); S=np.stack([vo+bed,vo+np.concatenate([np.zeros(dl),bed[:-dl]])*.95],1)*np.interp(np.arange(N)/SR,[0,.05,29.75,30],[0,1,1,0])[:,None]
    subprocess.run(['ffmpeg','-v','0','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000',f'mix{p}.wav'],input=np.tanh(S).astype(np.float32).tobytes()); ass(p)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f'mix{p}.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1]; er=np.sqrt((vo[e>.012]**2).mean())/np.sqrt((bed[e>.012]**2).mean()); print(p,re.findall(r'(?:I:|Peak:)\s+\S+',r),'voice/bed dB',round(20*np.log10(er),1))
