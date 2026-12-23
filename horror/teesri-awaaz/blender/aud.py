import numpy as np,subprocess,json,os
from scipy.signal import resample_poly,fftconvolve,butter,sosfilt
SR=48000
def rd(f):
    b=subprocess.run(['ffmpeg','-v','0','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(b,np.float32).copy()
def env(x,hop=480): n=len(x)//hop; return np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12)
def trim(x,maxgap=.42):
    e=env(x);on=e>max(e.max()*.03,.002);i=np.where(on)[0];a=max(0,i[0]-4);b=min(len(on),i[-1]+12); x=x[a*480:b*480];on=on[a:b]
    out=[];k=0
    while k<len(on):
        j=k
        while j<len(on) and on[j]==on[k]: j+=1
        seg=x[k*480:j*480]
        if not on[k] and (j-k)*.01>maxgap:
            n=int(maxgap*SR/2); seg=np.concatenate([seg[:n],seg[-n:]])
        out.append(seg);k=j
    return np.concatenate(out)
def norm(x,p=.10): 
    e=env(x);r=np.sqrt((e[e>e.max()*.15]**2).mean()); x=x*p/r; return np.tanh(x*1.0/.9)*.9
def pitch(x,semi,tempo=1.0):
    x.astype(np.float32).tofile('/tmp/claude-0/s/612931396647/scratchpad/film2/_t.raw'); r=2**(semi/12)
    f=f'asetrate={int(SR*r)},aresample={SR},atempo={tempo/r:.4f}'
    b=subprocess.run(['ffmpeg','-v','0','-f','f32le','-ar',str(SR),'-ac','1','-i','_t.raw','-af',f,'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(b,np.float32).copy()
rng=np.random.default_rng(1)
def ir(d,lp): 
    n=int(d*SR);x=rng.standard_normal(n)*np.exp(-np.arange(n)/n*6.5); return sosfilt(butter(2,lp,fs=SR,output='sos'),x)/25
def verb(x,d=1.2,w=.25,lp=4000): 
    y=fftconvolve(x,ir(d,lp)); z=np.zeros(len(y));z[:len(x)]=x; return z+w*y
L=[("1N1","YDKpOX93jhoDzNHZ6UA2"),("1M1","wvj1eBXuTtsB8USBaGY1"),("1A1","3cnOIIBUVcHFEL2NlPEi"),("1A2","sC5s6aIR89mHTLBxhgae"),("1A3","Vt9z8hTz5UavieOFXwfU"),("1M2","WLiFNH2bu3Ta46ar5a7P"),("1S1","UA0eeTMNahUy7Qve0kn7"),
("2N1","JhiyuRY2prNpB3yhedH2"),("2F1","7OgDULAXqdjJ05Zd9Pkb"),("2A1","yeNmbWAkzAao0qN7qtlw"),("2M1","Fdw6UI0gUSJZoKIjuO2R"),("2F2","4qLhNiKmns9tNjTHRTtk"),("2Q1","EEhvD3IPKjk8MJGCOF3L"),
("3Q1","3tkT1jesWwMbJbqWLuVX"),("3M1","QiMQkpDPyADS8BoeT7MW"),("3A1","hxXvmjmXyqA2usQQQXta"),("3Q2","UkghAQWXhGobuLzWz3Ld"),("3N1","0WCaEhB6M8MUCAIIcMzn"),
("4N1","3LbMVndcUa7QazQRHTZB"),("4F1","um3PRnZJrzVNIuntzLtS"),("4M1","ef7FYK2pcnQH2zZyroLz"),("4Q1","55nWtOGxIhXFdMDUmnHd"),("4F2","VIDpa02juFGXgeM4Q2qI"),("4S1","KnSd25py3eA6E6jUpFYu"),("4M2","4x5qZKNG1bDyJVttoSP3"),("4A1","2XFOUQaxuSJLSLAGurnC"),
("5N1","919btiLF89iCR3xyNr7u"),("5Q1","7MeFi7D1axaBSZRyZDpm"),("5G1","hcVbitgU5FN9rJBmJNUm"),("5A1","17IsSOb6aQQtzaRh1PgE"),("5S1","TVv6kf4qvrKhht6fVxQf"),("5A2","RA5Iyir5ZCGtVl6q4meL"),
("6N1","LQwjF1Q0WkRC9rbLFnBX"),("6A1","EfsGibK09fUl6uEnuH0L"),("6S1","VvjY0tpmNaQ6IE1HCI4b"),("6A2","asAYcYV6IlzkomDmDwvG"),("6N2","ezC3GbFj1d6ZJEgtNkku"),("6A3","Aws5cEiR95GxOHJt1S01"),("6M1","TstxbsD1lhQv7uAR0E8Y"),("6N3","tTTenuDWgQFzp8g9cIfz")]
if __name__=='__main__':
    os.makedirs('vox',exist_ok=True);D={}
    for k,g in L:
        x=trim(rd(f'raw/{g}.mp3')); w=k[1]
        if w=='A': x=pitch(x,-3.2,1.04)
        if w=='S': 
            a=pitch(x,-4);b=pitch(x,-9); n=min(len(a),len(b)); x=a[:n]*.8+b[:n]*.7
        x=norm(x); dry=len(x)
        if k in('2F1','2F2'): x=verb(x,1.6,.8,2600)*.9
        elif w=='S': x=verb(x,1.6,.5,3000)
        elif w=='G': x=verb(x,2.2,.9,5000)
        elif w!='N': x=verb(x,.6,.12)
        x.astype(np.float32).tofile(f'vox/{k}.f32'); e=env(x[:dry],4000); D[k]=dict(dur=round(dry/SR,2),env=[round(float(v),4) for v in e])
    json.dump(D,open('vox/d.json','w'))
    p=''
    for k,v in D.items():
        if k[0]!=p: print(); p=k[0]
        print(k,v['dur'],end=' | ')
    print()
