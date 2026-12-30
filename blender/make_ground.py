import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as g
import sys,os; D=sys.argv[1]+'/'; O=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/web/public/tex/'   # Poly Haven (CC0): aerial_ground_rock, gravelly_sand, aerial_grass_rock 2K
def ld(n,s): return np.asarray(Image.open(D+n+'.jpg').convert('RGB').resize((s,s),Image.LANCZOS)).astype(np.float32)
def flat(a,s,k): # iri miqyaslı parlaqlıq fərqini azalt
    m=a.mean((0,1)); return a-(np.stack([g(a[...,i],s,mode='wrap') for i in range(3)],-1)-m)*k
a=flat(ld('aerial_ground_rock',1024),90,.6); b=flat(ld('gravelly_sand',1024),60,.7)
l=a.mean(2,keepdims=True); a=l+(a-l)*.9; a=a*np.array([1.02,.98,.90]); Image.fromarray(np.clip(a,0,255).astype('u1')).save(O+'soil.webp',quality=80,method=6)
c=flat(ld('aerial_grass_rock',1024),90,.35); l=c.mean(2,keepdims=True); c=l+(c-l)*.62; c=c*np.array([.95,1.0,1.05]); Image.fromarray(np.clip(c,0,255).astype('u1')).save(O+'steppe.webp',quality=80,method=6)
for n in('soil','steppe'): im=np.asarray(Image.open(O+n+'.webp'))/255.; print(n,(im**2.2).mean((0,1)).round(3),__import__('os').path.getsize(O+n+'.webp')>>10)
