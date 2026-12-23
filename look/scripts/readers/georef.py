import warnings; warnings.filterwarnings('ignore')
import numpy as np, json
from scipy.optimize import least_squares
from scipy.ndimage import distance_transform_edt, map_coordinates, maximum_filter1d
from PIL import Image, ImageDraw
from grid import sections
SEC=sections()
def rc(s): # section -> row (0 north), col (0 west)
    r=(s-1)//6; c=(s-1)%6; return r,(5-c if r%2==0 else c)
def corners(p):
    v=np.array(p.convex_hull.exterior.coords)
    # section shapes are near-rectangles: extreme point on each diagonal
    f=lambda a,b:v[np.argmax(a*v[:,0]+b*v[:,1])]
    return dict(NW=f(-1,1),NE=f(1,1),SE=f(1,-1),SW=f(-1,-1))
def nodes(cells):
    N={}
    for (twp,rng,col0),lst in cells.items():
        for s in lst:
            for g in SEC.get((twp,rng,s),[]):
                if g.area<4e5: continue
                r,c=rc(s); c+=col0; k=corners(g)
                for q,(dr,dc) in dict(NW=(0,0),NE=(0,1),SE=(1,1),SW=(1,0)).items(): N.setdefault((r+dr,c+dc),[]).append(k[q])
    return {k:np.mean(v,0) for k,v in N.items()}
A=list(range(1,37)); N3=list(range(13,37)); W3=[4,5,6,7,8,9,16,17,18,19,20,21,28,29,30,31,32,33]; W3n=[s for s in W3 if s>=13]
E1=[1,12,13,24,25,36]; notE1=[s for s in A if s not in E1]
# name: page, cells {(twp,rng,column offset): sections}, page corners for NW,NE,SE,SW of the map (px)
M={
'pleasant':(24,{(37,13,0):A},[(100,448),(2068,448),(2068,2460),(100,2460)]),
'clearlake':(27,{(38,15,0):W3n},[(192,340),(1120,340),(1120,1672),(192,1672)]),
'richland':(27,{(36,15,0):W3},[(1217,628),(2092,622),(2098,2598),(1236,2608)]),
'fremont':(28,{(38,14,0):N3},[(192,192),(2092,192),(2092,1528),(192,1528)]),
'jamestown':(34,{(38,13,0):N3},[(180,172),(2140,172),(2140,1548),(180,1548)]),
'millgrove':(37,{(38,12,0):N3},[(160,372),(2100,372),(2100,1728),(160,1728)]),
'jackson':(38,{(37,12,0):A},[(212,560),(2140,560),(2140,2580),(212,2580)]),
'scott':(45,{(37,14,0):notE1},[(168,1788),(168,168),(2160,168),(2160,1788)]),
'york':(46,{(37,14,-5):E1,(37,15,1):W3},[(228,2668),(228,1420),(2200,1420),(2200,2668)]),
'otsego':(49,{(36,14,0):A},[(128,472),(2100,472),(2100,2488),(128,2488)]),
'steuben':(50,{(36,13,0):A},[(240,472),(2188,472),(2188,2448),(240,2448)]),
'salem':(53,{(36,12,0):A},[(108,496),(2068,496),(2068,2488),(108,2488)]),
}
def basis(uv,deg):
    u,v=uv[:,0],uv[:,1]; B=[np.ones_like(u),u,v,u*v]
    if deg>1: B+=[u*u,v*v,u*u*v,u*v*v]
    return np.stack(B,1)
class Fit:
    def __init__(s,name):
        s.name=name; s.page,cells,s.c=M[name]; s.N=nodes(cells); P=np.array(list(s.N.values()))
        s.o=P.mean(0); s.sc=5000.; ks=list(s.N); r0,r1=min(k[0] for k in ks),max(k[0] for k in ks); c0,c1=min(k[1] for k in ks),max(k[1] for k in ks)
        s.rows=(r0,r1); s.cols=(c0,c1)
        src=np.array([s.N[(r0,c0)],s.N[(r0,c1)],s.N[(r1,c1)],s.N[(r1,c0)]]); 
        s.B0=np.linalg.solve(basis(s.n(src),1),np.array(s.c,float))
        s.R=np.load(f'pg/p-{s.page}.npy'); s.ink=s.R<110
        s.edges=[(a,b) for a in ks for b in((a[0],a[1]+1),(a[0]+1,a[1])) if b in s.N]
    def n(s,p): return (np.asarray(p)-s.o)/s.sc
    def px(s,p,B=None):
        B=s.B if B is None else B; return basis(s.n(p),1 if len(B)==4 else 2)@B
