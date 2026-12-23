# purple additions of about 1981: keep a mark only when it is its own solid piece of ink, not the edge of a lake, a road or a shaded area
import sys,numpy as np,cv2
n=sys.argv[1]; src=open('sheet60.py').read(); ns={'__name__':'x'}; exec(src,ns)
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
im=np.asarray(Image.open(f'u60/{n}.ppm')).astype(np.int16); R,G,B=im[:,:,0],im[:,:,1],im[:,:,2]
pu=((R>125)&(B>105)&(np.minimum(R,B)-G>45)).astype(np.uint8); m,lab,st,_=cv2.connectedComponentsWithStats(pu,connectivity=8)
p=np.load(f'u60/{n}-purple.npy'); x,y=ns['to_px'](p[:,0],p[:,1]); dens=cv2.blur(pu.astype(np.float32),(61,61)); keep=[]
for X,Y,(l,s) in zip(x.round().astype(int),y.round().astype(int),p[:,2:4]):
    q=lab[max(0,Y-2):Y+3,max(0,X-2):X+3]; q=q[q>0]
    if not len(q): keep.append(False); continue
    bx,by,bw,bh,a=st[np.bincount(q).argmax()]; keep.append(bool(a/(l*s)<1.9 and a/(l*s)>.7 and max(bw,bh)<l+7 and s>=5.5 and dens[min(Y,dens.shape[0]-1),min(X,dens.shape[1]-1)]<.30))
keep=np.array(keep); nl=np.array([float(v) for v in ns['L']['/Neatline']]).reshape(-1,2)
np.save(f'u60/{n}-purple-keep.npy',keep); print(n,len(p),'kept',keep.sum())
