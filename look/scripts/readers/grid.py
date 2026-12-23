# section corners of the real survey, as a lattice for each township (UTM 16N, NAD83)
import json,numpy as np,pyproj
from shapely.geometry import shape
from shapely.ops import transform
L='/home/user/claude/steuben-carryover/layers/'
T=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform
def sections():
    out={}
    for f in json.load(open(L+'survey-sections.geojson'))['features']:
        i=f['properties']['id']; s=int(f['properties']['section'])
        t=i[4:9].lstrip('0'); 
        twp=int(i[4:7]) ; rng=int(i[9:12]) if i[8]=='N' else None
        g=transform(T,shape(f['geometry'])); out.setdefault((twp,rng,s),[]).append(g)
    return out
if __name__=='__main__':
    o=sections(); print(len(o)); ks=sorted({k[:2] for k in o},key=str); print(ks)
    for k in ks: print(k,sorted(s for a,b,s in o if (a,b)==k),[round(o[(a,b,s)][0].area/2.59e6,2) for a,b,s in o if (a,b)==k][:8])
