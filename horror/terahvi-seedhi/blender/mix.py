import numpy as np,json,re,subprocess,sys
from aud import rd,env,trim,pitch,verb,SR
from scipy.signal import butter,sosfilt
from scipy.ndimage import gaussian_filter1d
src=open('film.py').read(); i=src.index('LINES={'); LINES=eval(src[i+6:src.index('FAKEQ')]); D=json.load(open('vox/d.json')); TX=json.load(open('script.json'))
R=lambda g:rd(f'raw/{g}.mp3')
def pk(x,p): return x*p/np.abs(x).max()
def tr(x):
    e=env(x);i=np.where(e>e.max()*.05)[0]; return x[max(0,i[0]*480-240):(i[-1]+20)*480]
MUS=R('eVuB4S9YKbXlsygbqzlA');STING=pk(tr(R('583bdrE53oNqNEx9Ombx')),.75);RISE=pk(tr(R('FTUN4FGCDzMNTg13yYrm')),.4);STEP=pk(tr(R('TnLumX6v6ANUUZM7KAHI'))[:int(.7*SR)],.38);CREAK=pk(tr(R('d43538jNu2sCda290FEM')),.42);KNOCK=pk(tr(R('Q4tkk84yKfKo6QOotDX1')),.65);ROAR=pk(tr(R('uHWDVIkVkMcNJjdkGVJu')),.6);AMB=pk(R('sC9TCC04a8JiKWnk8cxr'),.16);BIRD=pk(R('Xsb2YF7bHcvQIFFJe9UQ'),.25);DIS=pk(tr(R('yOZZXDa56vlxEXgTMYIx')),.6)
e=env(KNOCK); on=[k*.01 for k in range(3,len(e)) if e[k]>e.max()*.35 and e[max(0,k-12):k].max()<e.max()*.35]; print('knocks',on,'dur',len(KNOCK)/SR,'rise',len(RISE)/SR,'creak',len(CREAK)/SR,'roar',len(ROAR)/SR,'dis',len(DIS)/SR,'sting',len(STING)/SR)
rng=np.random.default_rng(3); t=np.arange(int(1.6*SR))/SR
BOOM=np.sin(2*np.pi*(48*t+18*(1-np.exp(-t*9))))*np.exp(-t*3.2)*.7
sl=np.arange(int(.9*SR))/SR; SLAM=verb(pk(sosfilt(butter(2,900,fs=SR,output='sos'),rng.standard_normal(len(sl)))*np.exp(-sl*26)+.9*np.sin(2*np.pi*62*sl)*np.exp(-sl*9),.8),1.0,.4)
q=np.arange(int(.05*SR))/SR; TICK=pk(sosfilt(butter(2,[1800,5200],'band',fs=SR,output='sos'),rng.standard_normal(len(q)))*np.exp(-q*160),.22)
hb=np.arange(int(.22*SR))/SR; HB=np.sin(2*np.pi*(52*hb))*np.exp(-hb*16)*.5
def beats(a,b,per=.85):
    o=[];x=a
    while x<b: o+=[(x,HB,1),(x+.24,HB,.7)]; x+=per
    return o
st=lambda *T:[(x,STEP,1) for x in T]
FX={1:st(17.05,18.0,18.9,19.9,20.95)+[(16.9,RISE,.7),(21.05,BOOM,.9),(25.7,BOOM,.8),(28.65,STING,1),(28.75,ROAR,1)]+beats(22.9,28.4),
2:[(.2+.5*i,TICK,1) for i in range(5)]+st(11.4,11.75,12.1,12.45)+[(17.2,CREAK,1),(18.95,BOOM,.6),(22.12,STING,.75),(28.52,BOOM,1),(28.5,STING,.55)]+beats(19.5,22.0)+beats(26.9,28.4),
3:[(9.5,KNOCK,1),(10.5,KNOCK,1),(14.2,CREAK,1),(22.0,BOOM,.9),(25.9,RISE,.8),(29.3,BOOM,.8)]+beats(11.4,14.2),
4:[(13.0,RISE,.8),(16.85,STING,.9),(20.2,ROAR,.8),(20.2,BOOM,.9),(23.1,STING,.4),(27.62,SLAM,1),(28.6,BOOM,.5)]+beats(13.8,16.6)+st(25.5,25.75,26.0,26.25,26.5,26.75),
5:st(9.0,9.8,10.9,12.0,13.1,26.2,26.9)+[(12.55,BOOM,.9),(16.85,BOOM,1),(24.2,RISE,.9),(26.95,BOOM,1),(28.1,STING,1),(28.2,ROAR,1)]+beats(5,8.5,.95)+beats(20.4,24),
6:st(5.9,6.7,7.6,10.4,11.3,12.1)+[(.0,BOOM,.8),(9.0,RISE,.8),(12.7,DIS,1),(12.7,BOOM,1),(25.33,STING,.8),(28.55,BOOM,1),(28.6,STING,.5)]+beats(23.6,25.2)}
MO={1:0,2:27,3:52,4:20,5:44,6:58}
def ass(p):
    f=lambda x:'%d:%02d:%05.2f'%(x//3600,x//60%60,x%60)
    col={'N':'&H00FFFFFF','A':'&H0050D8FF','M':'&H009A9AFF','Q':'&H00D8E070','F':'&H00D8E070','S':'&H003030FF','G':'&H009A9AFF'}
    h="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
    h+="Style: C,Baloo 2,88,&H00FFFFFF,&H0,&H00100808,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,2,90,90,430,1\nStyle: T,Baloo 2,130,&H002A2AF0,&H0,&H00080408,&H80000000,-1,0,0,0,100,100,0,0,1,8,5,8,60,60,190,1\nStyle: P,Baloo 2,64,&H00FFFFFF,&H0,&H00080408,&H80000000,-1,0,0,0,100,100,0,0,1,6,3,8,60,60,360,1\nStyle: E,Baloo 2,84,&H00FFFFFF,&H0,&H001414A0,&H80000000,-1,0,0,0,100,100,0,0,1,9,3,8,60,60,230,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    dig='०१२३४५६'
    ev=[(0.15,3.4,'T','{\\fad(250,300)\\fscx112\\fscy112\\t(0,3200,\\fscx100\\fscy100)}तेरहवीं सीढ़ी'),(0.4,3.4,'P','{\\fad(250,300)}भाग %s / ६'%dig[p])]
    ev.append((28.75 if p!=6 else 28.95,29.98,'E','{\\fad(150,0)}'+('आगे... भाग %s में'%dig[p+1] if p<6 else 'समाप्त...?')))
    for l,s in LINES[p].items():
        k=f'{p}{l}'; ch=[]
        for ph in re.findall(r'.+?(?:\.\.\.[?]?|[।!?]+|$)(?:\s+|$)',TX[k]):
            w=ph.split(); n=max(1,round(len(ph)/21)); T=len(ph)/n; c=[]
            for x in w:
                if c and len(ch)<99 and n>1 and len(' '.join(c+[x]))>T+3: ch.append(' '.join(c)); c=[]; 
                c.append(x)
            if c: ch.append(' '.join(c))
        i=0
        while i<len(ch)-1:
            if len(ch[i])+len(ch[i+1])<=20 and (len(ch[i])<9 or len(ch[i+1])<7): ch[i]+=' '+ch.pop(i+1)
            else: i+=1
        W=[len(x)+(5 if x.endswith('...') else 3) for x in ch]; d=D[k]['dur']; a=s
        for x,ww in zip(ch,W):
            b=a+d*ww/sum(W); ev.append((a,b,'C','{\\c%s&\\fscx86\\fscy86\\t(0,110,\\fscx100\\fscy100)}%s'%(col[l[0]],x))); a=b
    open(f'cap{p}.ass','w').write(h+''.join(f'Dialogue: 0,{f(a)},{f(b)},{s},,0,0,0,,{x}\n' for a,b,s,x in ev))
for p in map(int,sys.argv[1:] or range(1,7)):
    N=30*SR; vo=np.zeros(N);fx=np.zeros(N)
    def put(B,x,at,g=1):
        i=int(at*SR); i0=max(0,-i); i=max(i,0); x=x[i0:i0+N-i]; B[i:i+len(x)]+=x*g
    for l,s in LINES[p].items():
        x=np.fromfile(f'vox/{p}{l}.f32',np.float32); put(vo,x,s,1.15 if l[0] in 'SN' else 1.0)
    for a,x,g in FX[p]: put(fx,x,a,g*.8)
    o=int(MO[p]*SR); mu=MUS[o:o+N]; mu=np.pad(mu,(0,N-len(mu))); mu=pk(mu,.34)
    am=np.resize(AMB,N)
    if p==6:
        g=np.interp(np.arange(N)/SR,[0,12.6,14.5,16.4,24.4,25.4,30],[1,1,.35,.0,.0,1,1]); mu*=g; am=am*g; put(fx,BIRD*np.interp(np.arange(len(BIRD))/SR,[0,.8,7,8.3],[0,1,1,0]),16.3,1)
    e=np.repeat(env(vo),480); e=np.pad(e,(0,N-len(e))); duck=1-.55*np.clip(gaussian_filter1d((e>.012).astype(float),SR*.09),0,1)
    bed=(mu+am)*duck+fx*(1-.25*(1-duck)); 
    dl=int(.011*SR); L=vo+bed; Rr=vo+np.concatenate([np.zeros(dl),bed[:-dl]])*.95
    fo=np.interp(np.arange(N)/SR,[0,.05,29.75,30],[0,1,1,0]); S=np.stack([L,Rr],1)*fo[:,None]; S=np.tanh(S*1.0)
    subprocess.run(['ffmpeg','-v','0','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000',f'mix{p}.wav'],input=S.astype(np.float32).tobytes())
    ass(p); r=subprocess.run(['ffmpeg','-hide_banner','-i',f'mix{p}.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1]
    er=np.sqrt((vo[e>.012]**2).mean())/np.sqrt((bed[e>.012]**2).mean()); print(p,re.findall(r'(?:I:|Peak:)\s+\S+',r),'voice/bed dB',round(20*np.log10(er),1))
