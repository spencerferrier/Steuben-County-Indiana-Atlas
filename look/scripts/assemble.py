"""Join the evidence for the two look-test moments onto one county frame.
Frame: metres, x east, z south, centre UTM 16N 666524.92, 4612124.58 (the engine's county frame)."""
import sys,json,warnings; warnings.filterwarnings('ignore')
W0='/tmp/claude-0/s/501647090064/scratchpad/co/'; sys.path.insert(0,W0)
import os; os.chdir(W0)
import numpy as np,cv2,rasterio,pyproj,shapefile
from PIL import Image
from scipy.ndimage import zoom,gaussian_filter,distance_transform_edt
from shapely.geometry import Polygon,LineString,MultiPolygon,Point,shape
from shapely.ops import unary_union,transform as stf
from shapely.prepared import prep
from houses80 import load,area,M
OUT='/home/user/claude/steuben-atlas/look/geo/'; LAY='/home/user/claude/steuben-carryover/layers/'
CX,CY=666524.92,4612124.58; T=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform
C=json.load(open('/home/user/claude/metz-interactive/src/cases/metz/geo/county.json')); case=json.load(open('/home/user/claude/steuben-atlas/src/cases/steuben/case.json')); F=case['facts']
loc=lambda p:np.c_[np.asarray(p)[:,0]-CX,-(np.asarray(p)[:,1]-CY)]
county=Polygon(C['outline'][0]).buffer(0)
R=8.; x0,z0,x1,z1=[v for v in county.bounds]; x0-=80;z0-=80;x1+=80;z1+=80; nx,nz=int((x1-x0)/R),int((z1-z0)/R)
G=lambda p:np.c_[(np.asarray(p)[:,0]-x0)/R,(np.asarray(p)[:,1]-z0)/R]
def fill(polys,val=1,dt=np.uint8):
    m=np.zeros((nz,nx),dt)
    for g in polys:
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type!='Polygon' or q.is_empty: continue
            cv2.fillPoly(m,[np.round(G(q.exterior.coords)*8).astype(np.int32)]+[np.round(G(i.coords)*8).astype(np.int32) for i in q.interiors],val,shift=3,lineType=cv2.LINE_8)
    return m
inside=fill([county])
# ground
r=rasterio.open(LAY+'terrain-30m.tif'); z=r.read(1).astype(np.float32); bad=z<0
if bad.any(): z[bad]=np.median(z[~bad])
z/=10
gx=x0+(np.arange(nx)+.5)*R; gz=z0+(np.arange(nz)+.5)*R
mapx=((gx+CX-r.transform.c)/30-.5).astype(np.float32); mapy=((r.transform.f-(CY-gz))/30-.5).astype(np.float32)
H=cv2.remap(cv2.GaussianBlur(z,(0,0),.8),*np.meshgrid(mapx,mapy),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# today's lakes, and 1880's own shape where the record says the lake was later drained or dammed
lakes=[]
for f in json.load(open(LAY+'water-areas.geojson'))['features']:
    if f['properties']['kind']!='lake or pond': continue
    g=stf(lambda x,y,*_:(np.asarray(x)-CX,-(np.asarray(y)-CY)),stf(T,shape(f['geometry']))).buffer(0)
    if g.area>9e3 and g.intersects(county): lakes.append(g)
# channels dug since, and small ponds that neither old map draws, are taken off both
opened=[g for l in lakes for g in getattr(l.buffer(-32).buffer(32).intersection(l.buffer(1)),'geoms',[l.buffer(-32).buffer(32).intersection(l.buffer(1))]) if g.geom_type=='Polygon' and g.area>1.6e4]
today=unary_union(opened).intersection(county); big=unary_union([g for g in opened if g.area>4e4]).intersection(county)
OLD=dict(fremont=[32],steuben=[39,92],jackson=[177,104],scott=[169],pleasant=[103])   # Cedar, Golden, Long, Hogback, Flint pond, Pigeon, Center
old=[]
for n,ids in OLD.items():
    for o in json.load(open(f'fit/{n}-areas.json')):
        if o['i'] in ids: old.append(Polygon(loc(o['ring'])).buffer(0).buffer(25).buffer(-50).buffer(25))
oldu=unary_union(old); lake80=unary_union([big]+old).intersection(county)
json.dump([round(o.area/4047) for o in old],sys.stdout); print()
w80,w40=fill([lake80]),fill([today])
# town plats of 1880, from the atlas tone, cut into blocks by today's streets
near=dict(pleasant=('angola',1250),fremont=('fremont',1100),steuben=('pleasant_lake',1100),richland=('metz',700),york=('metz',700),millgrove=('orland',900),salem=('hudson',900))
plats=[]
for n,(t,dm) in near.items():
    for o in json.load(open(f'fit/{n}-areas.json')):
        if o['near']==t and o['dist']<dm and o['area']<700: plats.append(Polygon(loc(o['ring'])).buffer(0))
for o in json.load(open('fit/steuben-areas.json')):
    if o['near']=='steubenville' and o['dist']<500: plats.append(Polygon(loc(o['ring'])).buffer(0))   # drawn as an empty grid
for o in json.load(open('fit/steuben-areas.json')):
    if o['near']=='hudson' and o['dist']<900: plats.append(Polygon(loc(o['ring'])).buffer(0))
plat=unary_union(plats).buffer(15).buffer(-30).buffer(15).difference(lake80)
# roads
tr=pyproj.Transformer.from_crs(4269,26916,always_xy=True).transform; allroads=[]
for s in shapefile.Reader('../tiger/tl_2024_18151_roads.shp').shapes():
    p=np.array(s.points); a,b=tr(p[:,0],p[:,1]); allroads.append(LineString(loc(np.c_[a,b])))
blocks=[b for b in getattr(plat.difference(unary_union(allroads).buffer(11)),'geoms',[plat]) if b.area>1500]
def join(pieces,lo,hi):
    """keep a 200 m piece if the old map draws it, or if its neighbours on both sides are drawn"""
    out=[]; run=None
    for key,grp in pieces.items():
        s=np.array([g[0] for g in grp]); k=s>=hi
        sm=np.convolve(np.pad(s,2,'edge'),np.ones(5)/5,'valid'); k|=sm>=lo
        for i in range(1,len(s)-1):
            if k[i-1] and k[i+1]: k[i]=True
        cur=[]
        for i,g in enumerate(grp):
            if k[i]: cur+=g[1] if not cur else g[1][1:]
            elif cur: out.append(cur); cur=[]
        if cur: out.append(cur)
    return [loc(c).round().astype(int).tolist() for c in out]
p80={}
for n in M:
    d=json.load(open(f'fit/{n}.json'))
    prev=None; rid=0
    for s,off,P,name,cls in d['roads']:
        if prev is None or np.hypot(P[0][0]-prev[0],P[0][1]-prev[1])>2: rid+=1
        p80.setdefault((n,rid),[]).append((s,P)); prev=P[-1]
road80=join(p80,.19,.24)
p40={}
for n in 'angola_west angola_east ashley clear_lake hamilton metz orland stroh'.split():
    prev=-9
    for rid,j,s,P,name in json.load(open(f'u40/{n}-roads.json')): p40.setdefault((n,rid,j-len(p40.get((n,rid),[])) if 0 else 0),[]).append((s,P))
q40={}
for k,g in p40.items():      # split where pieces are not consecutive (sheet edges)
    c=0; prev=None
    for s,P in g:
        if prev and np.hypot(P[0][0]-prev[0],P[0][1]-prev[1])>2: c+=1
        q40.setdefault((*k,c),[]).append((s,P)); prev=P[-1]
road40=join(q40,.3,.34)
# houses
h80=np.concatenate([loc(json.load(open(f'fit/{n}.json'))['houses']) for n in M]); 
def dedupe(P,d):
    keep=[]; from scipy.spatial import cKDTree; t=cKDTree(P); dead=set()
    for i in range(len(P)):
        if i in dead: continue
        keep.append(i); dead|={j for j in t.query_ball_point(P[i],d) if j>i}
    return np.array(keep)
bp=prep(plat.buffer(5)); wp=prep(lake80.buffer(-15)); cp=prep(county)
h80=np.array([p for p in h80 if cp.contains(Point(p)) and not bp.contains(Point(p)) and not wp.contains(Point(p))]); h80=h80[dedupe(h80,30)]
b40=[]
edge=county.exterior.buffer(28); ep=prep(edge); wp4=prep(today.buffer(-22))
for n in 'angola_west angola_east ashley clear_lake hamilton metz orland stroh'.split():
    o=np.load(f'u40/{n}.npz')['bld']; P=loc(np.load(f'u40/{n}-xy.npy'))
    for q,p in zip(o,P):
        g=Point(p)
        if cp.contains(g) and not ep.contains(g) and not wp4.contains(g): b40.append([p[0],p[1],q[2]*1.524,q[3]*1.524,q[4]])
b40=np.array(b40); b40=b40[dedupe(b40[:,:2],11)]
# the sheets print township lines as heavy dashes and township names in heavy capitals: neither is a building
twl=[]
for q in shapefile.Reader('../tiger/'+next(f for f in os.listdir('../tiger') if 'cousub' in f and f.endswith('.shp'))).shapes():
    P=np.array(q.points); a_,b_=tr(P[:,0],P[:,1]); ps=list(q.parts)+[len(P)]
    for i in range(len(ps)-1):
        l_=LineString(loc(np.c_[a_,b_][ps[i]:ps[i+1]]))
        if l_.intersects(county.buffer(50)): twl.append(l_.intersection(county.buffer(50)))
from scipy.spatial import cKDTree
import shapely
pts=shapely.points(b40[:,:2]); dt=shapely.distance(pts,unary_union(twl)); drd=shapely.distance(pts,unary_union(allroads)); dlk=shapely.distance(pts,today)
kin=np.array([len(q) for q in cKDTree(b40[:,:2]).query_ball_point(b40[:,:2],62)])
dash=(dt<16)|((dt<45)&(b40[:,2]>40)); letter=(drd>75)&(dlk>130)&(kin>=3)
print('dropped: township dashes',int(dash.sum()),'lettering',int((letter&~dash).sum())); b40=b40[~(dash|letter)]
print('1880 houses',len(h80),'1940 buildings',len(b40),'blocks',len(blocks),'road km 1880',round(sum(LineString(r).length for r in road80)/1e3),'1940',round(sum(LineString(r).length for r in road40)/1e3))
# rail
ll=lambda L:loc(np.c_[T(*np.array(L,float).T)]).round(1).tolist()
runs=lambda k:[dict(line=ll(r['line']),st=r['status']) for r in F[k]['runs']]
rail70=[l['pts'] for l in C['lines'] if l['cls']=='rail' and l.get('name') in('Penn Central RR','Indiana Northeastern Railway Co','')]+[ll(r['line']) for r in F['rail_1973']['runs']]
geo=dict(frame=dict(cx=CX,cy=CY,x0=x0,z0=z0,w=nx*R,d=nz*R),outline=[[round(a),round(b)] for a,b in county.simplify(4).exterior.coords],
 rail1870=rail70,wabash=runs('wabash_route'),valley=runs('valley_route'),electric=runs('electric_route'),
 road80=road80,road40=road40,h80=h80.round().astype(int).tolist(),b40=b40.round().astype(int).tolist(),
 blocks=[[[round(a),round(b)] for a,b in b.simplify(6).exterior.coords] for b in blocks],
 main40=[l['pts'] for l in C['lines'] if (l['cls']=='us20' or (l['cls']=='state' and l['spans'][0][0]<=1937))],
 creek=[l['pts'] for l in C['lines'] if l['cls']=='stream' and not any(w in (l.get('name') or '').lower() for w in('ditch','drain'))],
 towns=[dict(name=c['name'],at=ll([c['lonlat']])[0],first=c['first'][0],kind=c.get('kind'),group=c.get('group')) for c in case['communities'] if c.get('lonlat')])
s=8; dem=cv2.resize(cv2.GaussianBlur(H,(0,0),3),(nx//s,nz//s),interpolation=cv2.INTER_AREA); geo['dem']=dict(nx=nx//s,nz=nz//s,min=round(float(dem.min()),1),z=((dem-dem.min())*10).round().astype(int).ravel().tolist())
json.dump(geo,open(OUT+'county.json','w'),separators=(',',':')); print(os.path.getsize(OUT+'county.json')/1e6,'MB')
np.savez_compressed(W0+'surf.npz',H=H,inside=inside,w80=w80,w40=w40,plat=fill([plat]),x0=x0,z0=z0)
