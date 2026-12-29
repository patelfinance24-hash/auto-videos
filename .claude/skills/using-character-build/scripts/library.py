"""Picture catalogue of the parts library.  python library.py <clothes|skins|eyebrows|eyelashes|hair> [word] [-o sheet.jpg]
Face and body shape names, as text:  python library.py targets [folder]"""
import sys,os,glob
from PIL import Image,ImageDraw
a=[x for x in sys.argv[1:] if x!='-o']; o=sys.argv[sys.argv.index('-o')+1] if '-o' in sys.argv else a[0]+'.jpg'; a=[x for x in a if x!=o]
H=os.environ.get('CHARBUILD_HOME') or os.path.expanduser('~/.cache/character-build')
if a[0]=='targets':
    T=H+'/mpfb/data/targets/'; hide=('genitals','breast','buttocks','_images','macrodetails','asym','expression')
    if len(a)<2: print(*[x for x in sorted(os.listdir(T)) if os.path.isdir(T+x) and x not in hide]); sys.exit()
    n=sorted({x.split('.')[0] for x in os.listdir(T+a[1]) if '.target' in x}); print(*sorted({a[1]+'/'+('*'+x[2:] if x[:2] in('l-','r-') else x) for x in n}),sep='\n'); sys.exit()
D=(os.environ.get('CHARBUILD_HOME') or os.path.expanduser('~/.cache/character-build'))+'/data/'+a[0]+'/'; n=[x for x in sorted(os.listdir(D)) if os.path.isdir(D+x) and (len(a)<2 or a[1] in x) and 'genital' not in x]
S=170; C=8; W=Image.new('RGB',(C*S,(len(n)+C-1)//C*(S+16)),(30,30,34)); d=ImageDraw.Draw(W)
for i,x in enumerate(n):
    p=(i%C*S,i//C*(S+16)); t=glob.glob(D+x+'/*.thumb')
    if t: W.paste(Image.open(t[0]).convert('RGB').resize((S-4,S-4)),p)
    d.text((p[0]+2,p[1]+S-3),x[:28],fill='white'); print(x)
W.save(o,quality=88); print('->',o)
