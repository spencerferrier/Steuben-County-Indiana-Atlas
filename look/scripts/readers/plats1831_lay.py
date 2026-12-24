"""Lay the fitted plats on the county frame at 4 m. Run after plats1831_fit.py."""
import json,numpy as np,cv2,warnings; warnings.filterwarnings('ignore')
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from plats1831_fit import SEC,basis
CX,CY=666524.92,4612124.58; g=json.load(open('/home/user/steuben-county-indiana-atlas/look/geo/county.json')); F=g['frame']; x0,z0=F['x0'],F['z0']; R=4.; nx,nz=int(F['w']/R),int(F['d']/R)
Q=json.load(open('fit.json')); ids=np.zeros((nz,nx),np.uint8)
px=lambda p:np.round((np.c_[p[:,0]-CX,-(p[:,1]-CY)]-[x0,z0])/R).astype(np.int32)
for i,q in enumerate(Q,1):
    for (t,r,s),gs in SEC.items():
        if (t,r)==(q['t'],q['r']):
            for h in gs:
                for u in getattr(h,'geoms',[h]): cv2.fillPoly(ids,[px(np.array(u.exterior.coords))],i)
from scipy.ndimage import distance_transform_edt as edt
d,ix=edt(ids==0,return_indices=True); near=ids[ix[0],ix[1]]; near[d>150]=0
M=np.full((nz,nx),255,np.uint8)
for i,q in enumerate(Q,1):
    im=np.array(Image.open(q['file']).convert('L').reduce(2)); m=near==i; ys,xs=np.nonzero(m); a,b,c,e=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    yy,xx=np.mgrid[a:b,c:e]; E=xx*R+x0+R/2+CX; N=CY-(yy*R+z0+R/2); B=np.array(q['B']); o=np.array(q['o'])
    p=basis((np.c_[E.ravel(),N.ravel()]-o)/5000,2)@B; w=cv2.remap(im,p[:,0].reshape(E.shape).astype(np.float32),p[:,1].reshape(E.shape).astype(np.float32),cv2.INTER_AREA,borderValue=255)
    M[a:b,c:e]=np.where(m[a:b,c:e],w,M[a:b,c:e])
cv2.imwrite('mosaic.png',M); np.save('near.npy',near); print(M.shape)
cv2.imwrite('mv.jpg',cv2.resize(M,(2070,int(2070*nz/nx)),interpolation=cv2.INTER_AREA))
