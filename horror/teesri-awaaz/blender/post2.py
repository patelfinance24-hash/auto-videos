# post2.py <part> : shot frames -> 24 fps clips (motion interpolated inside each shot) -> graded video with sound and captions
import json,sys,os,subprocess as sp
from concurrent.futures import ThreadPoolExecutor
p=int(sys.argv[1]); O='clip'; os.makedirs(O,exist_ok=True); os.makedirs('out',exist_ok=True)
if p==1: S=[(k,a,b,24 if k=='i' else 12,'f24b/p1_%04d.png' if k=='i' else 'fr2/p1_%04d.png') for k,a,b in(('a',0,4.2),('b',4.2,7.9),('c',7.9,11.5),('d',11.5,15.0),('e',15.0,17.6),('f',17.6,21.6),('g',21.6,24.1),('h',24.1,28.7),('i',28.7,30))]
else: S=[(k,a,b,r,f'f/{k}/%04d.png') for k,a,b,r in json.load(open('shots.json')) if k[0]==str(p)]
def run(c): r=sp.run(c,capture_output=True,text=True); assert r.returncode==0,r.stderr[-1500:]
def clip(s):
    k,a,b,r,f=s; i0,i1=round(a*r),round(b*r); miss=[i for i in range(i0,i1) if not os.path.exists(f%i)]; assert not miss,(k,miss[:5],len(miss))
    n=round(b*24)-round(a*24); o=f'{O}/{p}{k}.mkv'; new=max(os.path.getmtime(f%i) for i in range(i0,i1))
    if not os.path.exists(o) or os.path.getmtime(o)<new:
        v='null' if r==24 else 'tpad=stop_mode=clone:stop_duration=0.5,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none'
        run(['nice','ffmpeg','-v','error','-y','-threads','2','-framerate',str(r),'-start_number',str(i0),'-t',f'{(i1-i0-.5)/r:.4f}','-i',f,'-frames:v',str(n),'-vf',v+f',tpad=stop_mode=clone:stop_duration=0.5,trim=end_frame={n},format=yuv444p','-c:v','libx264','-preset','veryfast','-crf','6',o])
    return o,n
L=list(ThreadPoolExecutor(2).map(clip,S)); N=sum(n for _,n in L); print('frames',N)
open(f'{O}/{p}.txt','w').write(''.join(f"file '{os.path.basename(o)}'\n" for o,_ in L))
G=os.environ.get('GRADE') or ("curves=all='0/0 0.12/0.17 0.35/0.45 0.7/0.78 1/1',eq=saturation=1.02" if p in(1,) else "curves=all='0/0 0.12/0.175 0.35/0.46 0.7/0.79 1/1',eq=saturation=0.94")
F=f"[0:v]setpts=N/24/TB,fps=24,tpad=stop_mode=add:stop_duration=3:color=black,setsar=1,format=gbrp,{G},unsharp=5:5:0.35,format=gbrp,split[a][b];[b]scale=270:480,curves=all='0/0 0.6/0 1/0.7',gblur=sigma=9,scale=1080:1920:flags=bilinear,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity=0.45,vignette=PI/9,noise=alls=4:allf=t,format=yuv420p,ass=cap{p}.ass:fontsdir=fonts,fade=t=out:st=29.8:d=0.18[v]"
run(['nice','ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{O}/{p}.txt','-i',f'mix{p}.wav','-filter_complex',F,'-map','[v]','-map','1:a','-t','30','-c:v','libx264','-preset','slow','-crf','18','-maxrate','16M','-bufsize','32M','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',f'out/teesri-awaaz-part{p}.mp4']); print('done',p)
