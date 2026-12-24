import json,re,collections as C,shapely
from shapely.geometry import shape
from shapely import STRtree
from shapely.ops import transform
import pyproj
T=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform
W=[]
for f in json.load(open('/home/user/steuben/steuben-carryover/layers/water-areas.geojson'))['features']:
    g=transform(T,shape(f['geometry'])).buffer(0)
    if g.area>80000: W.append([f['properties'].get('name'),g])
R={r['p']:r for r in json.load(open('beacon/real_noname.json'))}
S={}
for f in json.load(open('beacon/parcels.json')):
    k=re.sub(r'\D','',f['properties']['state_parcel_id'] or '')
    if k in R: S.setdefault(k,shape(f['geometry']).buffer(0))
print('water',len(W),'parcels',len(S), 'sample',next(iter(S.values())).bounds, W[0][1].bounds)
ks=list(S); tree=STRtree([w[1] for w in W])
res=[]
for k in ks:
    r=R[k]; g=S[k]
    home=r['cls'][:1]=='5' and r['cls'] not in('500','501','502','503','504','505','509','557','558','590','591','599') and r['imp']>=10000
    if not home: continue
    d=None;w=None
    for i in tree.query(g.buffer(300)):
        q=W[i][1].distance(g)
        if d is None or q<d: d,w=q,i
    res.append(dict(p=k,d=d,w=int(w) if w is not None else None,zip=r['zip'],st=r['st'],city=r['city'],twp=r['twp'],imp=r['imp'],land=r['land'],x=round(g.centroid.x),y=round(g.centroid.y),ac=g.area/4046.86))
json.dump(res,open('beacon/homes.json','w'))
un=C.Counter(r['w'] for r in res if r['d'] is not None and r['d']<=30)
print('homes',len(res),'shore',sum(un.values()))
for w,n in un.most_common(45):
    c=W[w][1].centroid; lo=pyproj.Transformer.from_crs(26916,4326,always_xy=True).transform(c.x,c.y); print(w,W[w][0],n,round(W[w][1].area/4046.86),'ac',[round(v,4) for v in lo])
