import sys; from sheet60 import *; from scipy.ndimage import map_coordinates
import shapefile
from shapely.geometry import LineString
sys.path.insert(0,'.')
def pieces(g,L=200.):
    m=max(1,round(g.length/L)); return [np.array([g.interpolate(t,normalized=True).coords[0] for t in np.linspace(k/m,(k+1)/m,9)]) for k in range(m)]
im=Image.open(f'u60/{n}.ppm'); 
a=np.asarray(im).max(2); dark=(np.clip(230-a.astype(np.float32),0,110)/110).astype(np.float32); del a,im
T=pyproj.Transformer.from_crs(4269,26916,always_xy=True).transform
nl=np.array([float(v) for v in L['/Neatline']]).reshape(-1,2); ux,uy=to_utm(nl[:,0]*DPI/72,(hgt-nl[:,1])*DPI/72); bx=(ux.min(),ux.max(),uy.min(),uy.max()); out=[]; rid=-1
for sr in shapefile.Reader('../tiger/tl_2024_18151_roads.shp').iterShapeRecords():
    rid+=1; d_=sr.record.as_dict()
    if d_['MTFCC'] not in('S1200','S1400'): continue
    p=np.array(sr.shape.points); x,y=T(p[:,0],p[:,1])
    if x.max()<bx[0] or x.min()>bx[1] or y.max()<bx[2] or y.min()>bx[3]: continue
    for j,P in enumerate(pieces(LineString(np.c_[x,y]))):
        if not(bx[0]<P[4,0]<bx[1] and bx[2]<P[4,1]<bx[3]): continue
        q=np.c_[to_px(P[:,0],P[:,1])]; t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[-t[:,1],t[:,0]]
        s=np.linspace(0,1,12,endpoint=False)[:,None]; qq=np.concatenate([q[i]+(q[i+1]-q[i])*s for i in range(8)]); nq=np.repeat(nn[:8],12,0); ds=np.arange(-18,19)
        pr=np.array([map_coordinates(dark,[qq[:,1]+nq[:,1]*k_,qq[:,0]+nq[:,0]*k_],order=1).mean() for k_ in ds]); b_=0
        for w in range(6,15):
            for i in range(len(ds)-w): b_=max(b_,min(pr[i],pr[i+w])-pr[i+2:i+w-1].mean())
        out.append((rid,j,round(float(b_),3),[[round(float(v),1) for v in c_] for c_ in P[[0,2,4,6,8]]],d_['FULLNAME'] or ''))
json.dump(out,open(f'u60/{n}-roads.json','w')); print(n,len(out),np.histogram([o[2] for o in out],np.arange(0,.9,.1))[0])
