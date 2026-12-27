"""Land cover of the county in five periods, on the atlas's 8 m grid, with one key. Writes evidence/cover/.
1940, 1960 and 2025 are mapped. 1854 and 1880 are reconstructed: the amounts follow the farm census, and the places are set by the rules below.
Usage: python build.py RAW_DIR   (made by fetch.py)"""
import sys,os,json,numpy as np,cv2,rasterio
from PIL import Image
from shapely import wkt
from shapely.ops import transform
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import reproject,Resampling
from scipy import ndimage as nd
RAW=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__))+'/../../'; EV=HERE+'evidence/'; OUT=EV+'cover/'
g=json.load(open(HERE+'geo/county.json')); st=json.load(open(HERE+'geo/story.json')); case=json.load(open(HERE+'../src/cases/steuben/case.json')); F=g['frame']; CX,CY,X0,Z0=F['cx'],F['cy'],F['x0'],F['z0']; NX,NZ=4175,3357; T=from_origin(CX+X0,CY-Z0,8,8); AC=64/4046.86
UNK,WOOD,MARSH,LAKE,CORN,CROP,HAY,GRASS,BUILT,OPEN,OAK,PRAIRIE=range(12)
im=lambda p:np.array(Image.open(EV+p)); px=lambda p:np.round((np.asarray(p,float)-[X0,Z0])/8-.5).astype(np.int32)
def poly(R):
    m=np.zeros((NZ,NX),np.uint8); [cv2.fillPoly(m,[px(r)],1) for r in R]; return m>0
def line(L):
    m=np.ones((NZ,NX),np.uint8); [cv2.polylines(m,[px(r)],False,0,1) for r in L if len(r)>1]; return cv2.distanceTransform(m,cv2.DIST_L2,5)*8
county=poly([g['outline']])
# ---- soils
D=json.load(open(RAW+'/soils.json')); I={r['mukey']:r for r in D['info']}; P=Transformer.from_crs(4326,26916,always_xy=True).transform
key=sorted(I); num={k:i+1 for i,k in enumerate(key)}; so=rasterize([(transform(P,wkt.loads(r['g'])),num[r['mukey']]) for r in D['rows']],(NZ,NX),transform=T,dtype='uint8')
by=lambda f,fill=0,t=np.float32:np.array([fill]+[f(I[k]) for k in key],t)[so]; name=lambda r:r['muname'].lower(); has=lambda *w:(lambda r:any(x in name(r) for x in w))
hyd=by(lambda r:float(r['hydclprs'] or 0)); slope=by(lambda r:float(r['slopegraddcp'] or 0)); sw=by(lambda r:r['musym']=='W',0,bool)
muck=by(has('muck','histosols','granby'),0,bool); dryp=by(has('carmi'),0,bool)                           # wet open ground; the one dry prairie soil
sandy=by(lambda r:1. if has('kosciusko','boyer','oshtemo','plainfield','chelsea','casco','ormas')(r) else .55 if has('metea','riddles','martinsville','brems')(r) else 0.)
Image.fromarray(np.where(so==0,255,hyd).astype(np.uint8)).save(OUT+'wet-soils-8m.png',optimize=True)
# ---- mapped years, in one key
done={}
for y in(1940,1960): c=im(f'{y}/cover-8m.png'); done[y]=np.select([c==1,c==2,c==3,c==4],[WOOD,MARSH,LAKE,UNK],OPEN).astype(np.uint8)
d=rasterio.open(RAW+'/cdl2025.tif'); a=np.zeros((NZ,NX),np.uint8); reproject(d.read(1),a,src_transform=d.transform,src_crs=d.crs,dst_transform=T,dst_crs=26916,resampling=Resampling.nearest)
key25=np.full(256,CROP,np.uint8); key25[0]=UNK; key25[[1,12,13]]=CORN; key25[[36,37,58]]=HAY; key25[[141,142,143,190]]=WOOD; key25[195]=MARSH; key25[[111,92]]=LAKE; key25[[121,122,123,124]]=BUILT; key25[[152,176]]=GRASS; key25[131]=OPEN; done[2025]=key25[a]
# ---- lakes: as drawn in 1880, and for 1854 the larger shapes of 1831 for the five that ditches lowered later
old=im('1880/lakes-and-plats-8m.png'); L80=((old==1)|(old==3))&county; L31=im('1831/lakes-8m.png')>127; lab,n=nd.label(L31)
LOWERED={'Center':(-1115,-258),'Cedar':(8400,-11022),'Hogback':(-7237,2507),'Silver':(-5436,1628),'Loon':(-4248,-730)}   # the middle of each on the survey plats; acres are in lakes_1831 in the case file
grow=np.zeros(n+1,bool)
mid=nd.center_of_mass(L31,lab,np.arange(1,n+1))
for i,(b,a) in enumerate(mid,1): grow[i]=any(np.hypot(a*8+X0-x,b*8+Z0-z)<60 for x,z in LOWERED.values())
assert grow.sum()==5,grow.sum()
L54=(L80|grow[lab])&county; land=county&~L80; land54=county&~L54
# ---- squares of ten acres on the survey's own lines
sec=next(l for l in st['lines'] if l['id']=='survey')['lines']; m=np.ones((NZ,NX),np.uint8); [cv2.polylines(m,[px(r)],False,0,1,cv2.LINE_4) for r in sec]; S,ns=nd.label(m); th=np.radians(1.3); zz,xx=np.mgrid[0:NZ,0:NX].astype(np.float32); u,v=xx*np.cos(th)-zz*np.sin(th),xx*np.sin(th)+zz*np.cos(th)
S=S[tuple(nd.distance_transform_edt(S==0,return_distances=False,return_indices=True))]; idx=np.arange(ns+1); lo=[nd.minimum(q,S,idx) for q in(u,v)]; hi=[nd.maximum(q,S,idx) for q in(u,v)]
f=[np.clip((q-l[S])/np.maximum(h[S]-l[S],1),0,.999) for q,l,h in zip((u,v),lo,hi)]; span=[np.clip(np.round((h-l)/25.15),1,None)[S] for l,h in zip(lo,hi)]; sq=(S.astype(np.int64)*4096+(f[0]*span[0]).astype(int)*64+(f[1]*span[1]).astype(int)); _,sq=np.unique(sq,return_inverse=True); sq=sq.reshape(NZ,NX); N=sq.max()+1
# ---- what drew or kept off a plow
rng=np.random.default_rng(1854); cell=lambda q,w=None:np.bincount(sq.ravel(),(q if w is None else q*w).ravel().astype(float),N); size=np.maximum(cell(land),1); mean=lambda q:cell(q,land)/size
patch=cv2.resize(rng.normal(0,1,(NZ//150+2,NX//150+2)).astype(np.float32),(NX,NZ),interpolation=cv2.INTER_CUBIC)
house=np.ones((NZ,NX),np.uint8); h=np.asarray([q[:2] for q in g['h80']],float); q=px(h); ok=(q[:,0]>=0)&(q[:,1]>=0)&(q[:,0]<NX)&(q[:,1]<NZ); house[q[ok,1],q[ok,0]]=0; dh=cv2.distanceTransform(house,cv2.DIST_L2,5)*8
r80=[r.get('p',r) if isinstance(r,dict) else r for r in g['road80']]; r80=[[p[:2] for p in r] if isinstance(r[0],(list,tuple)) else np.reshape(r,(-1,2)) for r in r80]; d80=line(r80); L=lambda *i:[r for l in st['lines'] if l['id'] in i for r in l['lines']]; d41=line(L('pigeon-road','roads-1841','trail-defiance','trails-1831'))
marsh=muck&land; mapped=((done[1940]==WOOD)|(done[1960]==WOOD))&land
wild=1.1*np.minimum(dh/500,1.6)+.5*np.minimum(d80/400,1.5)+.055*np.minimum(slope,20)+.9*(hyd>=50)+.35*patch
# ---- 1880: 126,875 acres improved, and 49,034 in woods. Every wood on the maps of 1940 or 1960 is kept, unless a farmhouse stood in it
W80=49034; keep=mapped&(dh>60)&~marsh; test=mean(wild.astype(np.float32)); need=W80-keep.sum()*AC; near=cv2.GaussianBlur(keep.astype(np.float32),(0,0),22); score=test+2.2*mean(near)+rng.normal(0,.25,N); w=keep.copy(); free=land&~marsh&~keep&(dh>70); area=cell(free)*AC; order=np.argsort(-np.where(area>2,score,-99)); take=np.zeros(N,bool); take[order[:np.searchsorted(np.cumsum(area[order]),need)]]=True; w|=take[sq]&free
IMP=126875; rest=land&~w; over=IMP-(rest&~marsh).sum()*AC                                               # if the census needs more plowed land than is dry, the edges of the marsh were drained first
dm=cv2.distanceTransform(marsh.astype(np.uint8),cv2.DIST_L2,5); mz=marsh.copy()
if over>0: t=np.sort(dm[marsh]); mz&=dm>t[min(len(t)-1,int(over/AC))]
c=np.full((NZ,NX),UNK,np.uint8); c[land]=OPEN; c[mz]=MARSH; c[w]=WOOD; c[county&L80]=LAKE; done[1880]=c
# ---- 1854: before the plow, then the land improved by then, shared among the townships by their people
prairie=(poly([json.load(open(EV+'1831/trails-and-prairie.json'))['prairie']])|(dryp&(np.hypot(*np.meshgrid(X0+4+8*np.arange(NX)+14142,Z0+4+8*np.arange(NZ)+4631))<2500)))&land54&~muck
oakland=cv2.GaussianBlur(sandy.astype(np.float32),(0,0),14)*(hyd<50)+.10*patch; can=land54&~muck&~prairie&(hyd<50)&(sandy>0); t=np.sort(oakland[can])[::-1]; OAKS=land54.sum()*AC/3; oak=can&(oakland>=t[min(len(t)-1,int(OAKS/AC))])
c=np.full((NZ,NX),UNK,np.uint8); c[land54]=WOOD; c[oak]=OAK; c[muck&land54]=MARSH; c[prairie]=PRAIRIE
IMP54=32125+(66365-32125)*.4; pop={r['place']:np.interp(1854,[1850,1860],r['values'][:2]) for r in case['series']['township_population']['rows']}; town={'Pleasant':450,'Millgrove':300,'Fremont':270}; ppl={k:v-town.get(k,0) for k,v in pop.items()}; tot=sum(ppl.values())
tn=np.ones((NZ,NX),np.uint8); [tn.__setitem__(tuple(px([t_['at']])[0][::-1]),0) for t_ in st['towns'] if t_['y0']<=1854 and 0<=px([t_['at']])[0][0]<NX and 0<=px([t_['at']])[0][1]<NZ]; dt=cv2.distanceTransform(tn,cv2.DIST_L2,5)*8   # towns begun by 1854
could=(done[1880]==OPEN)&land54&~muck; ease=(1.7*np.exp(-(dt/750)**2)+1.5*prairie+.75*oak+1.2*np.exp(-d41/700)+1.1*np.exp(-dh/220)+.4*np.exp(-d80/250)-.07*slope-.6*(hyd>=50)+.45*patch).astype(np.float32); sc=mean(cv2.GaussianBlur(ease,(0,0),16))+rng.normal(0,.13,N); made=np.zeros((NZ,NX),bool); share={}
for t_ in st['townships']:
    n_=t_['name'].replace(' Township',''); tw=poly([t_['edge']])&county; want=IMP54*ppl[n_]/tot; fr=could&tw; ar=cell(fr)*AC; o=np.argsort(-np.where(ar>2,sc,-99)); k=np.zeros(N,bool); k[o[:np.searchsorted(np.cumsum(ar[o]),want)]]=True; made|=k[sq]&fr; share[n_]=[round(want),round((k[sq]&fr).sum()*AC),round(float((k[sq]&fr).sum()/max((tw&land54).sum(),1)),2)]
c[made]=OPEN; c[L54]=LAKE; done[1854]=c
# ---- write, and count
NAMES=['unknown','woods','marsh','lake','corn','other crop','hay','grass','built','open','oak opening','prairie']; rep={}
for y,c in sorted(done.items()):
    c=np.where(county,c,UNK).astype(np.uint8); done[y]=c; Image.fromarray(c).save(OUT+f'{y}.png',optimize=True); n=np.bincount(c.ravel(),minlength=12); rep[y]={NAMES[i]:round(n[i]*AC) for i in range(1,12) if n[i]}; rep[y]['unknown']=round((county&(c==0)).sum()*AC); print(y,rep[y],os.path.getsize(OUT+f'{y}.png')//1024,'KB')
print('township: wanted, made, share of land',share); # how well the rules alone find the woods that were later mapped, before any are kept
k=land&~marsh; s=test[sq][k][::37]; m_=mapped[k][::37]; r=s.argsort().argsort(); auc=(r[m_].mean()-(m_.sum()-1)/2)/(~m_).sum(); print('rule against later woods, AUC',round(float(auc),2),'; later woods within the marsh soils',round((mapped&marsh).sum()*AC),'acres; kept',round(keep.sum()*AC))
x,z=[np.arange(n)*8+4+o for n,o in((NX,X0),(NZ,Z0))]; me=[t_['at'] for t_ in st['towns'] if t_['name']=='Metz'][0]; q=np.ix_(abs(z-me[1])<2300,abs(x-me[0])<2300)
for y in(1854,1880): c=done[y][q]; k=county[q]; print('around Metz',y,{NAMES[i]:round(float((c[k]==i).mean()),2) for i in range(1,12) if (c[k]==i).any()})
json.dump(dict(acres=rep,townships_1854=share),open(RAW+'/report.json','w'))
