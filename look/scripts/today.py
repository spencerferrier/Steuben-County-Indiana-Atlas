"""Buildings of today from Microsoft's US Building Footprints (Indiana, version 2, ODbL).
Usage: unzip -p Indiana.geojson.zip | python scripts/today.py"""
import sys,json,re,os,collections,numpy as np,pyproj,shapely
from shapely.geometry import Polygon
HERE=os.path.dirname(os.path.abspath(__file__))+'/../'; g=json.load(open(HERE+'geo/county.json')); CX,CY=666524.92,4612124.58
T=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform; county=Polygon(g['outline']).buffer(0); shapely.prepare(county)
first=re.compile(r'\[\s*(-8\d\.\d+),\s*(4\d\.\d+)'); out=[]; when=collections.Counter(); n=0
for l in sys.stdin:
    m=first.search(l)
    if not m: continue
    n+=1; x,y=float(m[1]),float(m[2])
    if not(-85.23<x<-84.78 and 41.50<y<41.79): continue
    f=json.loads(l.strip().rstrip(',')); r=np.array(f['geometry']['coordinates'][0]); a,b=T(r[:,0],r[:,1]); p=Polygon(np.c_[a-CX,-(b-CY)])
    if not county.contains(p.centroid): continue
    when[(f.get('properties') or {}).get('capture_dates_range') or 'not given']+=1
    q=p.minimum_rotated_rectangle; c=np.array(q.exterior.coords); e=[np.hypot(*(c[i+1]-c[i])) for i in(0,1)]; k=int(e[1]>e[0]); v=c[k+1]-c[k]
    out.append([round(p.centroid.x),round(p.centroid.y),round(e[k]),round(e[1-k]),round(float(np.degrees(np.arctan2(v[1],v[0])))),round(p.area)])
A=np.array([o[5] for o in out]); print(n,'in the state file,',len(out),'in the county'); print('photo dates',when.most_common(6)); print('square metres',np.percentile(A,[5,50,95,99.5]).round(),'over 2,000 m2',(A>2000).sum(),'over 10,000 m2',(A>10000).sum())
json.dump([o[:5] for o in out],open(HERE+'geo/buildings-now.json','w'),separators=(',',':'))
