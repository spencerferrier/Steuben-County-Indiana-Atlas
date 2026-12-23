import sys,numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter,percentile_filter,zoom
import glob
def ink(f):
    a=np.array(Image.open(f)).astype(np.float32)
    s=a[::8,::8]; bg=percentile_filter(s,75,size=15); bg=zoom(bg,(a.shape[0]/bg.shape[0],a.shape[1]/bg.shape[1]),order=1)
    return (a/np.maximum(bg,40)) 
for f in sorted(glob.glob('pg/p-*.pgm')):
    r=ink(f); np.save(f.replace('.pgm','.npy'),np.clip(r*200,0,255).astype(np.uint8)); print(f,r.shape,(r<.55).mean().round(3))
