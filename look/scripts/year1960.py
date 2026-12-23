"""Join the sheets of about 1960, and the purple additions of about 1981, onto the county frame.
Usage: python scripts/year1960.py LAYERS_DIR READER_DIR   (READER_DIR holds u60/, written by readers/sheet60.py, filt60.py, purple81.py and roads60.py)"""
from ground import *
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from shapely.ops import unary_union
U=sys.argv[2].rstrip('/')+'/u60/'; EV=HERE+'evidence/1960/'; os.makedirs(EV,exist_ok=True)
IN='orland angola_west angola_east clear_lake stroh ashley hamilton edon'.split(); MI='bronson_south kinderhook camden'.split(); PU='angola_west angola_east ashley'.split()
l2=lambda p:np.c_[np.asarray(p)[:,0]-CX,-(np.asarray(p)[:,1]-CY)]
county=Polygon(g['outline']).buffer(0); wet=unary_union([Polygon(r[0],r[1:]).buffer(0) for f in json.load(open(LAY+'water-areas.geojson'))['features'] if f['properties']['kind']=='lake or pond' for r in rings(f)])
def dedupe(P,d):
    t=cKDTree(P); dead=set(); keep=[]
    for i in range(len(P)):
        if i in dead: continue
        keep.append(i); dead|={j for j in t.query_ball_point(P[i],d) if j>i}
    return keep
def tidy(b):
    pt=shapely.points(b[:,:2]); ok=shapely.contains(county,pt)&~shapely.contains(wet.buffer(-28),pt); b=b[ok]; return b[dedupe(b[:,:2],9)]
M=.0254/400*24000   # metres a pixel: 400 dots an inch at 1:24,000
b60=[]
for n in IN+MI:
    b=np.load(U+n+'.npz')['bld']; k=np.load(U+n+'-why.npy')==0; xy=np.load(U+n+'-xy.npy'); v=np.c_[xy,b[:,2]*M,b[:,3]*M,b[:,4]][k]
    json.dump(v.round(1).tolist(),open(EV+n+'-houses.json','w'),separators=(',',':')); b60.append(np.c_[l2(v),v[:,2:]])
b60=tidy(np.concatenate(b60)); roads=[LineString(l) for l in json.load(open(GEO+'roads-2024.json'))]; near=unary_union(roads)
pt=shapely.points(b60[:,:2]); far=(shapely.distance(pt,near)>95)&(shapely.distance(pt,wet)>140); kin=np.array([len(q) for q in cKDTree(b60[:,:2]).query_ball_point(b60[:,:2],62)]); letter=far&(kin>=3)
crowd=np.array([len(q) for q in cKDTree(b60[:,:2]).query_ball_point(b60[:,:2],110)]); dr=shapely.distance(pt,near); L_,S_=b60[:,2],b60[:,3]
letter|=(crowd<12)&(((dr>50)&(L_>17)&(S_<16.5))|((L_/S_>2.6)&(S_<13.5)))   # strokes of place names and dashes of the county line
print('lettering dropped',letter.sum()); b60=b60[~letter]
b81=[]
for n in PU:
    v=np.load(U+n+'_81-purple.npy')[np.load(U+n+'_81-purple-keep.npy')]; v[:,2:4]*=M; json.dump(v.round(1).tolist(),open(EV+n+'-added-by-1981.json','w'),separators=(',',':')); b81.append(np.c_[l2(v),v[:,2:]])
b81=tidy(np.concatenate(b81)); d,_=cKDTree(b60[:,:2]).query(b81[:,:2]); print('1981 marks within 9 m of a 1960 house',(d<9).sum()); b81=b81[d>=9]
def join(P,lo,hi):
    out=[]
    for grp in P.values():
        s=np.array([q[0] for q in grp]); k=(s>=hi)|(np.convolve(np.pad(s,2,'edge'),np.ones(5)/5,'valid')>=lo)
        for i in range(1,len(s)-1): k[i]|=k[i-1]&k[i+1]
        cur=[]
        for i,q in enumerate(grp):
            if k[i]: cur+=q[1] if not cur else q[1][1:]
            elif cur: out.append(cur); cur=[]
        if cur: out.append(cur)
    return [l2(c).round().astype(int).tolist() for c in out]
q={}
for n in IN+MI:
    D_=json.load(open(U+n+'-roads.json')); json.dump(D_,open(EV+n+'-roads.json','w'),separators=(',',':')); c=0; prev=None
    for rid,j,s,L,name in D_:
        if prev and (prev[0]!=rid or np.hypot(L[0][0]-prev[1][0],L[0][1]-prev[1][1])>2): c+=1
        q.setdefault((n,c),[]).append((s,L)); prev=(rid,L[-1])
road60=[r for r in join(q,.3,.34) if county.intersects(LineString(r))]
json.dump(dict(b60=b60.round().astype(int).tolist(),b81=b81.round().astype(int).tolist(),road60=road60),open(GEO+'map1960.json','w'),separators=(',',':'))
print('houses 1960',len(b60),'added by 1981',len(b81),'roads km',round(sum(LineString(r).length for r in road60)/1e3))
# ground: woods, marsh and today's water
ok=wood=blue=np.zeros((3500,4300),np.float32)
for n in IN+MI:
    z_=np.load(U+n+'.npz'); o=z_['ok']; ok=np.maximum(ok,o); wood=np.maximum(wood,z_['wood']*o); blue=np.maximum(blue,z_['blue']*o)
i0,j0=int(round((x0+17200)/R)),int(round((z0+14000)/R)); ok,wood,blue=[a[j0:j0+nz,i0:i0+nx] for a in(ok,wood,blue)]; ins=fill([[np.array(g['outline'])]])
lake=w40; el=lambda k:cv2.getStructuringElement(2,(k,k))
wm=cv2.morphologyEx((cv2.GaussianBlur(wood,(0,0),1.5)>.42).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); wm[lake>0]=0
mm=((cv2.GaussianBlur(blue,(0,0),3)>.055)&(lake==0)).astype(np.uint8); mm=cv2.morphologyEx(cv2.morphologyEx(mm,cv2.MORPH_OPEN,el(9)),cv2.MORPH_CLOSE,el(11)); mm[lake>0]=0; nomap=(ok<.5)&(ins>0)
print('woods km2',round((wm&ins).sum()*64/1e6,1),'marsh km2',round((mm&ins).sum()*64/1e6,1),'not on the sheets km2',round(nomap.sum()*64/1e6,1),'1940 woods km2',round(((cov==1)&(ins>0)).sum()*64/1e6,1))
cv=np.zeros((nz,nx),np.uint8); cv[mm>0]=2; cv[wm>0]=1; cv[lake>0]=3; cv[nomap]=4; Image.fromarray(cv).save(EV+'cover-8m.png',optimize=True)
img=base([241,238,222]); img=mix(img,(156,190,124),wm*.92); img=mix(img,(196,216,205),mm*.8*(1-wm*.55)); img*=(light*(1+grain*.5))[...,None]
yy,xx=np.mgrid[0:nz,0:nx]; img=mix(img,(66,120,150),mm*((yy%9<1.5)&(((xx+(yy//9)*7)%16)<9))*.8); img=water(img,lake,(146,200,216),(118,180,202),(40,100,134),False)
hatch=((xx+yy)%26<5)&nomap; g_=img.mean(2,keepdims=True); img=np.where(nomap[...,None],g_*.55+np.array([232,228,216])*.45,img); img=mix(img,(140,132,118),hatch*.55); save(img,'ground-1960.jpg')
ys,xs=np.nonzero(wm&cv2.erode(ins,np.ones((9,9),np.uint8))); k=rng.choice(len(ys),min(11000,len(ys)),replace=False); json.dump((np.c_[xs[k],ys[k]]*R+[x0,z0]).round().astype(int).tolist(),open(GEO+'trees-1960.json','w'),separators=(',',':'))
