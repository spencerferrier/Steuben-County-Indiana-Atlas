import sys
from houses80 import *
import pyproj, shapefile
from shapely.geometry import LineString
from scipy.ndimage import gaussian_filter1d
ROADS='/tmp/claude-0/s/501647090064/scratchpad/tiger/tl_2024_18151_roads.shp'
def road_lines():
    T=pyproj.Transformer.from_crs(4269,26916,always_xy=True).transform; out=[]
    r=shapefile.Reader(ROADS)
    for sr in r.iterShapeRecords():
        d=sr.record.as_dict()
        if d['MTFCC'] not in('S1100','S1200','S1400','S1630','S1640'): continue
        p=np.array(sr.shape.points); x,y=T(p[:,0],p[:,1]); out.append((LineString(np.c_[x,y]),d['FULLNAME'] or '',d['MTFCC']))
    return out
def pieces(g,L=200.):
    n=max(1,round(g.length/L)); return [np.array([g.interpolate(t,normalized=True).coords[0] for t in np.linspace(k/n,(k+1)/n,9)]) for k in range(n)]
if __name__=='__main__':
    n=sys.argv[1]; f,o,X=houses(n); A=area(f)
    # drop hits on the printed section numerals, which sit at section centers
    cen=np.array([g.centroid.coords[0] for (t,r,_c),l in M[n][1].items() for s in l for g in SEC.get((t,r,s),[]) if g.area>4e5])
    cp=f.px(cen); d=np.min(np.hypot(o[:,None,0]-cp[None,:,0],o[:,None,1]-cp[None,:,1]),1)
    side=np.minimum(o[:,2],o[:,3]); ok=(d>34)|((side>=8)&(o[:,4]<.12))
    dark=np.clip((170-f.R.astype(np.float32))/170,0,1); kept=[]
    for g,name,cls in road_lines():
        for P in pieces(g):
            if not A.contains(Point(P[4])): continue
            q=f.px(P); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[-t[:,1],t[:,0]]
            qq=np.concatenate([q[i]+(q[i+1]-q[i])*np.linspace(0,1,8,endpoint=False)[:,None] for i in range(8)]); nq=np.repeat(nn[:8],8,0)
            ds=np.arange(-20,21); pr=np.array([map_coordinates(dark,[qq[:,1]+nq[:,1]*k,qq[:,0]+nq[:,0]*k],order=1,mode='constant').mean() for k in ds])
            best=0; off=0
            for w in(5,6,7,8,9):          # two printed lines w pixels apart with clear paper between
                for i in range(0,len(ds)-w):
                    s=min(pr[i],pr[i+w])-pr[i+2:i+w-1].mean()
                    if s>best: best,off=s,ds[i]+w/2
            kept.append((round(float(best),3),round(float(off)/f.pxm if hasattr(f,'pxm') else off/.208,1),[[round(float(v),1) for v in p] for p in P[[0,2,4,6,8]]],name,cls))
    json.dump(dict(houses=X[ok].round(1).tolist(),roads=kept),open(f'fit/{n}.json','w'))
    s=np.array([k[0] for k in kept]); print(n,'houses',ok.sum(),'of',len(ok),'road pieces',len(s),np.histogram(s,np.arange(0,1.01,.1))[0])
    im=Image.fromarray(f.R).convert('RGB'); D=ImageDraw.Draw(im)
    for b,_,P,*_r in kept: D.line([tuple(p) for p in f.px(P)],fill=(0,140,0) if b>.3 else (230,150,0) if b>.2 else (220,120,220),width=3)
    for x,y in o[ok,:2]: D.ellipse([x-13,y-13,x+13,y+13],outline=(230,0,0),width=2)
    im.save(f'fit/{n}-r.png')
