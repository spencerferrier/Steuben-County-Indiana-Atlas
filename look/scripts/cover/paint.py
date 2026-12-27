"""Paint the land cover pictures and the wet soils for the layer sandbox: evidence/cover/YEAR.png to geo/cover-YEAR.webp, on the county's relief.
The colors come from "cover" in sandbox-layers.json, so the key and the picture always match. Unknown ground is left clear."""
import json,os,numpy as np,cv2
from PIL import Image
import re
H=os.path.dirname(os.path.abspath(__file__))+'/../../'; g=json.load(open(H+'geo/county.json')); D=g['dem']; S=json.load(open(H+'sandbox-layers.json'))['cover']
z=cv2.GaussianBlur(cv2.resize(np.array(D['z'],np.float32).reshape(D['nz'],D['nx'])/10,(4175,3357),interpolation=cv2.INTER_CUBIC),(0,0),3); gy,gx=np.gradient(z,8.); sh=np.clip(1-(gx+gy)*2.2,.8,1.14)[...,None]
C=np.zeros((12,3),np.float32)
for k in S.values():
    for i in k['classes']: C[i]=[int(k['color'][j:j+2],16) for j in(1,3,5)]
def save(a,y):   # a is colour and clearness, 0 to 255
    a=a.astype(np.float32); a[...,:3]*=a[...,3:]/255; a=cv2.resize(a,(4096,3293),interpolation=cv2.INTER_AREA); a[...,:3]/=np.maximum(a[...,3:]/255,1/255)
    f=f'{H}geo/cover-{y}.webp'; Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA').save(f,quality=74,method=4); print(y,os.path.getsize(f)//1024,'KB')
# wet soils: at least half of the soil is hydric. In this county every soil is under 10 percent or over 85, so the line is not a close call
w=np.array(Image.open(H+'evidence/cover/wet-soils-8m.png')); w=(w>=50)&(w<255)&(np.array(Image.open(H+'evidence/cover/2025.png'))>0); k=re.search(r'"over": "wet", "color": "#(\w+)"',open(H+'sandbox-layers.json').read())[1]
save(np.dstack([(np.full((*w.shape,3),[int(k[j:j+2],16) for j in(0,2,4)],np.float32)*sh).clip(0,255),w*190.]),'wet'); print('wet acres',round(w.sum()*64/4046.86))
for y in(1854,1880,1940,1960,2025):
    c=np.array(Image.open(f'{H}evidence/cover/{y}.png')); used={i for i in range(1,12) if (c==i).any()}; assert all(C[i].any() for i in used),y
    print(sorted(used),end=' '); save(np.dstack([(C[c]*sh).clip(0,255),(c>0)*255.]),y)
