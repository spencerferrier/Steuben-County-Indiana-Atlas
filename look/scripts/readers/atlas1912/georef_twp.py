"""Fit the Pleasant Township page of the 1912 atlas to the section corners."""
import sys,json,numpy as np; sys.path.insert(0,'/home/user/steuben-county-indiana-atlas/look/scripts/readers')
import grid; grid.L='/home/user/steuben/steuben-carryover/layers/'
import georef as G
from scipy.optimize import least_squares
from scipy.ndimage import uniform_filter1d,gaussian_filter,map_coordinates
from PIL import Image,ImageDraw
from shapely.geometry import LineString,Point
W='/home/user/steuben/work/'; CX,CY=666524.92,4612124.58
G.SEC=grid.sections()
N=G.nodes({(37,13,0):G.A}); P=np.array(list(N.values())); o=P.mean(0); n=lambda p:(np.asarray(p,float)-o)/5000
a=np.asarray(Image.open(W+'a1912/p29.png').convert('L')).astype(np.float32); dark=np.clip((150-a)/150,0,1)
c=[(170,605),(1863,609),(1845,2350),(170,2350)]
src=np.array([N[(0,0)],N[(0,6)],N[(6,6)],N[(6,0)]]); B0=np.linalg.solve(G.basis(n(src),1),np.array(c,float))
H=uniform_filter1d(dark,61,axis=1); V=uniform_filter1d(dark,61,axis=0)
E=[(N[p],N[q],p[0]==q[0]) for p in N for q in((p[0],p[1]+1),(p[0]+1,p[1])) if q in N]
t=np.linspace(.04,.96,40)[:,None]; Sx=np.concatenate([p*(1-t)+q*t for p,q,_ in E]); ew=np.repeat([h for *_,h in E],40); Bs=G.basis(n(Sx),2); B=np.vstack([B0,np.zeros((4,2))]); reg=np.array([0,0,0,.6,1,1,1.6,1.6])[:,None]
for sig,tol in((10,1),(5,1),(2.5,1),(1.3,1)):
    Hs=gaussian_filter(H,(sig,1)); Vs=gaussian_filter(V,(1,sig)); m=max(np.percentile(Hs,99.5),np.percentile(Vs,99.5)); B1=B.copy()
    def res(x):
        q=x.reshape(8,2); p=Bs@q; k=[p[:,1],p[:,0]]; v=np.where(ew,map_coordinates(Hs,k,order=1,mode='nearest'),map_coordinates(Vs,k,order=1,mode='nearest'))/m
        return np.concatenate([1-np.clip(v,0,1),(reg*(q-B1)).ravel()*.04])
    B=least_squares(res,B.ravel(),diff_step=1e-3,max_nfev=60).x.reshape(8,2)
off=[]
for k,(p,q,h) in enumerate(E):
    Q=(Bs@B)[k*40:(k+1)*40]; prof=[map_coordinates(dark,[Q[:,1]+(d if h else 0),Q[:,0]+(0 if h else d)],order=1).mean() for d in range(-14,15)]; j=int(np.argmax(prof)); off.append((j-14,prof[j]))
off=np.array(off); g=off[:,1]>.45; print('edges',len(E),'clear',g.sum(),'rms px',np.sqrt((off[g,0]**2).mean()).round(2),'about 5.4 m a pixel')
fwd=lambda p:G.basis(n(p),2)@B
def inv(q):
    q=np.asarray(q,float); x=np.tile(o,(len(q),1))
    J=(fwd([o+[1000,0]])-fwd([o]))[0]/1000,(fwd([o+[0,1000]])-fwd([o]))[0]/1000; Ji=np.linalg.inv(np.array(J).T)
    for _ in range(12): x=x+(q-fwd(x))@Ji.T
    return x
if __name__=='__main__':
    im=Image.open(W+'a1912/p29.png').convert('RGB'); d=ImageDraw.Draw(im)
    for p,q,_ in E: r=fwd([p,q]); d.line([tuple(r[0]),tuple(r[1])],fill=(255,0,0),width=2)
    pl=[(915,512),(915,560),(916,620),(916,690),(919,730),(926,780),(936,835),(950,863),(972,890),(985,930),(988,1000)]
    p2=[(277,0),(290,70),(318,150),(345,240),(368,335),(393,385),(425,435),(485,510),(550,585),(600,670),(650,745),(700,775),(745,787),(825,790)]
    pg=np.array([(150+x,480+y) for x,y in pl]+[(1000+x/2,1550+y/2) for x,y in p2]); d.line([tuple(x) for x in pg],fill=(0,0,255),width=2)
    im.crop((950,900,1550,2050)).resize((1200,2300)).save('/tmp/claude-0/s/753154322642/scratchpad/scan/chk.png')
    L=inv(pg); print(np.abs(fwd(L)-pg).max()); L=L-[CX,CY]; print(L.round().tolist()); json.dump(L.round(1).tolist(),open(W+'a1912/electric-township-plate.json','w'))
    from electric_lidar import RUNS
    A=LineString(L)
    for k,p in RUNS: q=np.array(p)-[CX,CY]; print(k,[round(A.distance(Point(x))) for x in q], q[0].round(),q[-1].round())
