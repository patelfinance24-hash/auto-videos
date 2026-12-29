"""Turn a voice recording into lip-sync data.
  python voice.py line.mp3 --text "the exact words spoken" [--words words.json] [-o line.json]
--words: real timings [["word",start,end],...] if the voice tool gives them (best). Without them the words are spread over the parts of the recording that contain sound."""
import argparse,subprocess,json,os,re,numpy as np
A=argparse.ArgumentParser(); A.add_argument('audio'); A.add_argument('--text'); A.add_argument('--words'); A.add_argument('-o'); a=A.parse_args(); assert a.text or a.words,'give --text or --words'
SR=48000; r=subprocess.run(['ffmpeg','-v','error','-i',a.audio,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True); x=np.frombuffer(r.stdout,np.float32); n=len(x)//960; assert n,'no sound in '+a.audio
e=np.sqrt((x[:n*960].reshape(n,960)**2).mean(1)); e/=e.max()+1e-9 # loudness, 50 steps a second
if a.words: W=json.load(open(a.words)); W=W['words'] if isinstance(W,dict) else W
else:
    T=a.text.split(); v=np.convolve(e,np.ones(5)/5,'same')>.06; c=np.cumsum(v)/max(1,v.sum()); at=lambda q:float(np.searchsorted(c,min(q,.99999)))/50
    L=np.cumsum([0]+[len(re.sub(r'[^\w\u0900-\u097f]','',w))+1 for w in T],dtype=float); L/=L[-1]; W=[[w,at(L[i]),at(L[i+1])] for i,w in enumerate(T)]
o=a.o or os.path.splitext(a.audio)[0]+'.json'; json.dump(dict(audio=os.path.abspath(a.audio),words=W,env=[round(float(q),3) for q in e]),open(o,'w'),ensure_ascii=False); print(o,round(n/50,2),'s',len(W),'words')
