import warnings; warnings.filterwarnings('ignore')
import numpy as np,sys,json
from georef import *
from scipy.ndimage import binary_opening,label,find_objects,uniform_filter
from scipy.optimize import fsolve
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union
def load(name):
    f=Fit(name); z=np.load(f'fit/{name}.npz'); f.B=z['B']; f.o=z['o']; return f
def inv(f,px):
    # page pixel -> UTM by Newton from a linear start
    px=np.asarray(px,float); P=np.array(list(f.N.values())); q=f.px(P); A=np.c_[np.ones(len(q)),q]
    X=np.c_[np.ones(len(px)),px]@np.linalg.lstsq(A,P,rcond=None)[0]
    for _ in range(12):
        r=px-f.px(X); e=5.; Jx=(f.px(X+[e,0])-f.px(X))/e; Jy=(f.px(X+[0,e])-f.px(X))/e
        D=Jx[:,0]*Jy[:,1]-Jy[:,0]*Jx[:,1]; X=X+np.c_[(r[:,0]*Jy[:,1]-r[:,1]*Jy[:,0])/D,(r[:,1]*Jx[:,0]-r[:,0]*Jx[:,1])/D]
    return X
def area(f):
    _,cells,_=M[f.name]; return unary_union([g for (t,r,_c),l in cells.items() for s in l for g in SEC.get((t,r,s),[])]).buffer(25)
def houses(name):
    f=load(name); a=f.R; ink=a<95
    o=binary_opening(ink,np.ones((6,6))); L,n=label(o); out=[]
    for i,s in enumerate(find_objects(L),1):
        h,w=s[0].stop-s[0].start,s[1].stop-s[1].start; m=(L[s]==i); 
        if not(6<=h<=13 and 6<=w<=13) or m.mean()<.85 or max(h,w)/min(h,w)>1.45: continue
        y,x=(s[0].start+s[0].stop-1)/2,(s[1].start+s[1].stop-1)/2
        # a square stands clear: the ring round it is mostly paper
        y0,y1,x0,x1=s[0].start-4,s[0].stop+4,s[1].start-4,s[1].stop+4
        if min(y0,x0)<0: continue
        r=ink[y0:y1,x0:x1]; ring=np.ones(r.shape,bool); ring[2:-2,2:-2]=0
        out.append((x,y,h,w,r[ring].mean()))
    out=np.array(out); X=inv(f,out[:,:2]); A=area(f); keep=np.array([A.contains(Point(p)) for p in X])&(out[:,4]<.42)
    return f,out[keep],X[keep]
if __name__=='__main__':
    n=sys.argv[1]; f,o,X=houses(n); np.save(f'fit/{n}-houses.npy',X); print(n,len(X))
    im=Image.fromarray(f.R).convert('RGB'); d=ImageDraw.Draw(im)
    for x,y,*_ in o: d.ellipse([x-13,y-13,x+13,y+13],outline=(230,0,0),width=2)
    im.save(f'fit/{n}-h.png')
