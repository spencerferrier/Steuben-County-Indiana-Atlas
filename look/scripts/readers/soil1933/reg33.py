"""Fit the 1933 soil map to the section corners of the whole county."""
import sys,json,numpy as np; sys.path.insert(0,'/home/user/steuben-county-indiana-atlas/look/scripts/readers')
import grid; grid.L='/home/user/steuben/steuben-carryover/layers/'
import georef as G
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy.optimize import least_squares
from scipy.ndimage import uniform_filter1d,gaussian_filter,map_coordinates
CX,CY=666524.92,4612124.58; W='/home/user/steuben/work/s1933/'
def basis(uv,deg=3):
    u,v=uv[:,0],uv[:,1]; return np.stack([u**i*v**j for d in range(deg+1) for i in range(d,-1,-1) for j in [d-i]],1)
n=lambda p:(np.asarray(p,float)-[CX,CY])/16000
def fit():
    SEC=grid.sections(); E=[]
    for (t,r,s),gs in SEC.items():
        for g in gs:
            if g.area<1.5e6: continue
            k=G.corners(g)
            for a,b,h in(('NW','NE',1),('NW','SW',0)): E.append((k[a],k[b],h))
            if s>=31: E.append((k['SW'],k['SE'],1))
    a=np.asarray(Image.open(W+'map.png').convert('RGB')).max(2).astype(np.float32); dark=np.clip((130-a)/110,0,1)
    O=np.array(json.load(open('/home/user/steuben-county-indiana-atlas/look/geo/county.json'))['outline'],float)*[1,-1]
    f=lambda i,j:O[np.argmax(i*O[:,0]+j*O[:,1])]+[CX,CY]
    src=np.array([f(-1,1),f(1,1),f(1,-1),f(-1,-1)]); dst=np.array([(1082,459),(6428,460),(6440,4690),(1092,4742)],float); print(src-[CX,CY])
    B=np.zeros((10,2)); B[:4]=0; q=n(src); A4=np.c_[np.ones(4),q,q[:,0]*q[:,1]]; s=np.linalg.solve(A4,dst); B[0],B[1],B[2],B[4]=s[0],s[1],s[2],s[3]
    H=uniform_filter1d(dark,41,axis=1); V=uniform_filter1d(dark,41,axis=0); t=np.linspace(.04,.96,30)[:,None]
    Sx=np.concatenate([p*(1-t)+q*t for p,q,_ in E]); ew=np.repeat([bool(h) for *_,h in E],30); Bs=basis(n(Sx)); reg=np.array([0,0,0,.5,.5,.5,1,1,1,1])[:,None]
    for sig in(12,6,3,1.5):
        Hs=gaussian_filter(H,(sig,1)); Vs=gaussian_filter(V,(1,sig)); m=max(np.percentile(Hs,99.3),np.percentile(Vs,99.3)); B1=B.copy()
        def res(x):
            Q=x.reshape(10,2); p=Bs@Q; k=[p[:,1],p[:,0]]; v=np.where(ew,map_coordinates(Hs,k,order=1,mode='nearest'),map_coordinates(Vs,k,order=1,mode='nearest'))/m
            return np.concatenate([1-np.clip(v,0,1),(reg*(Q-B1)).ravel()*.03])
        B=least_squares(res,B.ravel(),diff_step=1e-3,max_nfev=25).x.reshape(10,2)
    off=[];P=Bs@B
    for k,(p,q,h) in enumerate(E):
        Q=P[k*30:(k+1)*30]; prof=[map_coordinates(dark,[Q[:,1]+(d if h else 0),Q[:,0]+(0 if h else d)],order=1).mean() for d in range(-14,15)]; j=int(np.argmax(prof)); off.append((*Q[15],h,j-14,prof[j]))
    off=np.array(off); g=off[:,4]>.4; print('edges',len(E),'clear',g.sum(),'rms px',np.sqrt((off[g,3]**2).mean()).round(2),'p90',np.percentile(abs(off[g,3]),90)); np.savez(W+'fit.npz',B=B,off=off); return B
if __name__=='__main__': fit()
else:
    B=np.load(W+'fit.npz')['B']; fwd=lambda p:basis(n(p))@B
