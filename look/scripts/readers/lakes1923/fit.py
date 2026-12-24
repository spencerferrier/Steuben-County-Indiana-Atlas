"""Fit a 1923 state lake survey to today's shoreline and read its cottage squares.
Frame: metres, x east, z south, from UTM 16N 666524.92, 4612124.58."""
import sys,json,glob,numpy as np,cv2,pyproj
from shapely.geometry import shape,Polygon
from shapely.ops import transform as stf,unary_union
from scipy.spatial import cKDTree
S='/tmp/claude-0/s/753154322642/scratchpad/lk/'
T=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform; CX,CY=666524.92,4612124.58
W=[(f['properties'],stf(lambda x,y,*_:(np.asarray(x)-CX,-(np.asarray(y)-CY)),stf(T,shape(f['geometry']))).buffer(0)) for f in json.load(open('/home/user/steuben/steuben-carryover/layers/water-areas.geojson'))['features']]
def lake(name):
    g=[q for p,q in W if name.lower() in str(p).lower()]; return g
def dens(ring,step=8):
    L=ring.length; return np.array([ring.interpolate(d).coords[0] for d in np.arange(0,L,step)])
if __name__=='__main__':
    for n in('gage','george','james','crooked'):
        for g in lake(n): print(n,round(g.area/4046.86),'acres',[round(v) for v in g.bounds])
    print(W[0][0])
