"""Usage: python plats1831_fit.py FOLDER_OF_PLAT_SCANS. Plats: https://archive.org/details/in-plss-federal-plats
Fit the twelve federal survey plats of 1831 to the section corners, then lay them on the county frame."""
import sys,json,warnings,numpy as np; warnings.filterwarnings('ignore')
from scipy.optimize import least_squares
from scipy.ndimage import distance_transform_edt as edt,map_coordinates
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from grid import sections
SEC=sections(); P=sys.argv[1].rstrip('/')+'/' if len(sys.argv)>1 else './'
# corners of the block used, in eighths of the scan: x0,x1,y0,y1, first and last section row, last whole column
C={(38,12):(97,762,425,765,3,6,6),(38,13):(66,732,413,751,3,6,6),(38,14):(76,734,421,759,3,6,6),(38,15):(56,283,424,765,3,6,2),
(37,12):(78,740,75,758,0,6,6),(37,13):(72,738,78,757,0,6,6),(37,14):(66,730,84,759,0,6,6),(37,15):(48,274,80,754,0,6,2),
(36,12):(50,717,80,746,0,6,6),(36,13):(62,722,87,757,0,6,6),(36,14):(38,710,86,754,0,6,6),(36,15):(34,262,97,767,0,6,2)}
def rc(s): r=(s-1)//6; c=(s-1)%6; return r,(5-c if r%2==0 else c)
def corners(p):
    v=np.array(p.convex_hull.exterior.coords); f=lambda a,b:v[np.argmax(a*v[:,0]+b*v[:,1])]
    return dict(NW=f(-1,1),NE=f(1,1),SE=f(1,-1),SW=f(-1,-1))
def basis(uv,deg):
    u,v=uv[:,0],uv[:,1]; B=[np.ones_like(u),u,v,u*v]
    if deg>1: B+=[u*u,v*v]
    return np.stack(B,1)
def nodes(t,r):
    N={}
    for s in range(1,37):
        for g in SEC.get((t,r,s),[]):
            if g.area<4e5: continue
            a,b=rc(s); k=corners(g)
            for q,(dr,dc) in dict(NW=(0,0),NE=(0,1),SE=(1,1),SW=(1,0)).items(): N.setdefault((a+dr,b+dc),[]).append(k[q])
    return {k:np.mean(v,0) for k,v in N.items()}
def run(t,r,copy=0):
    x0,x1,y0,y1,r0,r1,cl=C[(t,r)]; N={k:v for k,v in nodes(t,r).items() if r0<=k[0]<=r1 and k[1]<=cl}
    import glob; f=sorted(glob.glob(f'{P}img_T{t}NR{r}E*'))[0]; im=np.array(Image.open(f).convert('L').reduce(2))
    o=np.mean(list(N.values()),0); sc=5000.; n=lambda p:(np.asarray(p)-o)/sc
    src=np.array([N[(r0,0)],N[(r0,cl)],N[(r1,cl)],N[(r1,0)]]); dst=np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)*4
    B=np.linalg.solve(basis(n(src),1),dst); E=[(a,b) for a in N for b in((a[0],a[1]+1),(a[0]+1,a[1])) if b in N]
    S=np.concatenate([N[a]+(N[b]-N[a])*np.linspace(.04,.96,60)[:,None] for a,b in E]); D=edt(im>150)
    for deg,cap in((1,28),(1,14),(2,9),(2,6)):
        if deg==2 and len(B)==4: B=np.vstack([B,np.zeros((2,2))])
        A=basis(n(S),deg)
        def res(q):
            p=A@q.reshape(-1,2); d=map_coordinates(D,[p[:,1],p[:,0]],order=1,mode='nearest'); return np.minimum(d,cap)
        s=least_squares(res,B.ravel(),x_scale=np.maximum(1,np.abs(B.ravel())*.01+1),diff_step=1e-4,max_nfev=80); B=s.x.reshape(-1,2)
    d=res(B.ravel()); return dict(t=t,r=r,o=o.tolist(),B=B.tolist(),on=float((d<1.6).mean()),nodes=len(N)),f
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as X
    with X(4) as ex: R=list(ex.map(run,*zip(*C)))
    for q,f in R: print(q['t'],q['r'],'nodes',q['nodes'],'share of section lines on ink',round(q['on'],2),'px per mile',np.round(np.linalg.norm(np.array(q['B'])[1:3],axis=1)/5000*1609,1))
    json.dump([dict(q,file=f) for q,f in R],open('fit.json','w'))
